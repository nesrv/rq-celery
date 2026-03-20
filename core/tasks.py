import time

from django.core.cache import cache
from django.core.mail import send_mail
from django.tasks import task


@task
def send_email_task(emails, message, job_id):
    total = len(emails)
    cache.set(f"job_{job_id}", {"total": total, "sent": 0}, timeout=300)
    for i, email in enumerate(emails):
        if i > 0:
            time.sleep(1)
        send_mail("Сообщение", message, None, [email], fail_silently=False)
        cache.set(f"job_{job_id}", {"total": total, "sent": i + 1}, timeout=300)
