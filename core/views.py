import uuid

from django.shortcuts import render
from django.views.decorators.http import require_http_methods

from kombu.exceptions import OperationalError as KombuOperationalError
from redis.exceptions import ConnectionError as RedisConnectionError

from core.celery_tasks import send_email_celery_task
from core.tasks import send_email_task


def _parse_emails(text):
    return [p.strip() for p in text.splitlines() if p.strip()]


def _send(emails, message, queue="low"):
    if not emails:
        return "Список email пуст.", None
    if not message.strip():
        return "Введите текст сообщения.", None
    if queue not in ("high", "low"):
        queue = "low"
    try:
        job_id = str(uuid.uuid4())
        try:
            send_email_celery_task.apply_async(
                (emails, message, job_id),
                queue=queue,
            )
            return f"В очередь Celery ({queue}): {len(emails)} писем", job_id
        except (RedisConnectionError, KombuOperationalError, OSError):
            send_email_task.enqueue(emails=emails, message=message, job_id=job_id)
            return f"В очередь (Django Tasks): {len(emails)} писем — Redis недоступен", job_id
    except Exception as e:
        return f"Ошибка: {e}", None


@require_http_methods(["GET", "POST"])
def index(request):
    emails = []
    msg = None
    job_id = None
    if request.method == "POST":
        emails = _parse_emails(request.POST.get("email", ""))
        queue = request.POST.get("queue", "low")
        msg, job_id = _send(emails, request.POST.get("message", ""), queue=queue)
    ctx = {"emails": emails, "success_message": msg, "job_id": job_id}
    tpl = "core/partials/email_list.html" if request.htmx and request.method == "POST" else "core/index.html"
    return render(request, tpl, ctx)


@require_http_methods(["GET"])
def status(request, job_id):
    from django.core.cache import cache

    data = cache.get(f"job_{job_id}")
    if not data:
        return render(request, "core/partials/status.html", {"sent": 0, "total": 0, "done": False, "job_id": job_id})
    sent, total = data["sent"], data["total"]
    done = sent >= total
    return render(request, "core/partials/status.html", {"sent": sent, "total": total, "done": done, "job_id": job_id})