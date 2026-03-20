# Деплой RQ-проекта (Django, Celery, Redis) на VPS

Домен: **alekseeva.h1n.ru**  
Проект: рассылка email, фоновые задачи Celery, очереди high/low.

---

## 1. Подготовка сервера

```bash
sudo apt update && sudo apt upgrade -y
sudo apt install -y git curl build-essential
```

---

## 2. Redis

Проект использует Redis для Celery (брокер) и кэша (прогресс отправки).

```bash
sudo apt install -y redis-server
sudo systemctl enable redis-server
sudo systemctl start redis-server
redis-cli ping
# Ожидаемо: PONG
```

---

## 3. SSH-ключ для GitHub

Чтобы клонировать по `git@github.com:...`:

```bash
ssh-keygen -t ed25519 -C "rq-vps" -f ~/.ssh/id_ed25519 -N ""
cat ~/.ssh/id_ed25519.pub
```

1. GitHub → Settings → SSH Keys → Add  
2. Вставьте содержимое `id_ed25519.pub`

Проверка:
```bash
ssh -T git@github.com
# Ожидаемо: "Hi username! You've successfully authenticated..."
```

---

## 4. uv

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
export PATH="$HOME/.local/bin:$PATH"
# Добавьте в ~/.bashrc: export PATH="$HOME/.local/bin:$PATH"
```

---

## 5. Развёртывание приложения

```bash
cd /root
git clone git@github.com:ВАШ_USER/RQ.git RQ
cd RQ

uv venv --python 3.13
source .venv/bin/activate
uv sync
uv pip install gunicorn
```

> Замените `ВАШ_USER` на ваш GitHub username или организацию.

---

## 6. Переменные окружения

```bash
nano /root/RQ/.env
```

Пример для production (дополните под свой SMTP):

```env
SECRET_KEY=<сгенерируйте: python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())">
DEBUG=False
ALLOWED_HOSTS=alekseeva.h1n.ru,www.alekseeva.h1n.ru,127.0.0.1,localhost

# Email (SMTP)
EMAIL_HOST=mail.alekseeva.h1n.ru
EMAIL_PORT=587
EMAIL_USE_TLS=true
EMAIL_HOST_USER=alekseeva
EMAIL_HOST_PASSWORD=ваш_пароль
DEFAULT_FROM_EMAIL=noreply@alekseeva.h1n.ru

# Redis (по умолчанию localhost:6379 — оставить пустым или явно)
# CELERY_BROKER_URL=redis://127.0.0.1:6379/0
```

Systemd-сервисы загружают этот файл через `EnvironmentFile`. Убедитесь, что в `config/settings.py` SECRET_KEY, DEBUG и ALLOWED_HOSTS читаются из `os.environ.get()`, либо задайте их в `.env`.

---

## 7. Миграции и статика

```bash
cd /root/RQ
source .venv/bin/activate
python manage.py migrate
python manage.py collectstatic --noinput
python manage.py createsuperuser
mkdir -p media
```

---

## 8. Systemd-сервисы

### 8.1. Веб-приложение (rq-lab)

```bash
sudo nano /etc/systemd/system/rq-lab.service
```

```ini
[Unit]
Description=RQ-Lab Django (alekseeva.h1n.ru)
After=network.target redis-server.service

[Service]
User=root
Group=root
WorkingDirectory=/root/RQ
Environment="PATH=/root/RQ/.venv/bin:/usr/local/bin:/usr/bin:/bin"
EnvironmentFile=/root/RQ/.env
ExecStart=/root/RQ/.venv/bin/gunicorn config.wsgi:application -b 127.0.0.1:8000 -w 1
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
```

### 8.2. Celery worker (rq-lab-celery)

```bash
sudo nano /etc/systemd/system/rq-lab-celery.service
```

```ini
[Unit]
Description=RQ-Lab Celery worker
After=network.target redis-server.service

[Service]
User=root
Group=root
WorkingDirectory=/root/RQ
Environment="PATH=/root/RQ/.venv/bin:/usr/local/bin:/usr/bin:/bin"
EnvironmentFile=/root/RQ/.env
ExecStart=/root/RQ/.venv/bin/celery -A config worker -Q high,low -l info
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
```

Запуск:

```bash
sudo systemctl daemon-reload
sudo systemctl enable rq-lab rq-lab-celery
sudo systemctl start rq-lab rq-lab-celery
sudo systemctl status rq-lab rq-lab-celery
```

---

## 9. Nginx

```bash
sudo apt install -y nginx
sudo nano /etc/nginx/sites-available/rq-lab
```

```nginx
server {
    listen 80;
    server_name alekseeva.h1n.ru www.alekseeva.h1n.ru;

    client_max_body_size 10M;

    location /static/ {
        alias /root/RQ/staticfiles/;
    }

    location /media/ {
        alias /root/RQ/media/;
    }

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_connect_timeout 120s;
        proxy_send_timeout 120s;
        proxy_read_timeout 120s;
    }
}
```

```bash
sudo ln -s /etc/nginx/sites-available/rq-lab /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl reload nginx
```

---

## 10. SSL (Let's Encrypt)

```bash
sudo apt install -y certbot python3-certbot-nginx
sudo certbot --nginx -d alekseeva.h1n.ru -d www.alekseeva.h1n.ru
```

---

## 11. Обновление приложения

### Вручную

```bash
cd /root/RQ
git pull origin master
source .venv/bin/activate
uv sync
python manage.py migrate --noinput
python manage.py collectstatic --noinput
sudo systemctl restart rq-lab rq-lab-celery
```

### Через GitHub Actions (CI/CD)

При push в ветку `master` workflow `.github/workflows/deploy.yml` выполняет деплой по SSH.

**GitHub Secrets:**
- `SSH_PRIVATE_KEY` — приватный ключ для root@alekseeva.h1n.ru (см. laba.md, шаг 8)

---

## 12. DNS (alekseeva.h1n.ru)

| Тип | Имя | Значение |
|-----|-----|----------|
| A | alekseeva | IP_VPS |
| CNAME | www.alekseeva | alekseeva.h1n.ru |

---

## 13. Проверка

- https://alekseeva.h1n.ru
- https://alekseeva.h1n.ru/admin/
- https://alekseeva.h1n.ru/admin/django_rq/ (RQ Dashboard, если django_rq включён)

---

## 14. Устранение 504 Gateway Timeout

Если Nginx отдаёт 504, увеличьте таймауты в блоке `location /`:

```nginx
proxy_connect_timeout 120s;
proxy_send_timeout 120s;
proxy_read_timeout 120s;
```

Затем:

```bash
sudo nginx -t && sudo systemctl reload nginx
```

Проверка бэкенда:
```bash
curl -s -o /dev/null -w "%{http_code}" http://127.0.0.1:8000/
# Ожидаемо: 200
```

Логи:
```bash
sudo journalctl -u rq-lab -n 50
sudo journalctl -u rq-lab-celery -n 50
```

---

## 15. Мониторинг

```bash
free -h
htop

# Redis
redis-cli info

# Celery
/root/RQ/.venv/bin/celery -A config inspect active
```
