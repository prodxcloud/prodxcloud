import logging
import os
from django.conf import settings
from celery import shared_task
from django.core.mail import send_mail

logger = logging.getLogger(__name__)


def tail(filepath: str, lines: int = 50) -> str:
    """Return the last `lines` lines from a file as a string."""
    if not os.path.exists(filepath):
        return f"Log file not found: {filepath}"

    # Read file in reverse to avoid loading huge files
    with open(filepath, 'rb') as f:
        f.seek(0, os.SEEK_END)
        end = f.tell()
        block_size = 1024
        data = b''
        while end > 0 and data.count(b'\n') <= lines:
            read_size = block_size if end - block_size > 0 else end
            f.seek(end - read_size)
            data = f.read(read_size) + data
            end -= read_size

    try:
        txt = data.decode('utf-8', errors='replace')
    except Exception:
        txt = data.decode('latin-1', errors='replace')

    return '\n'.join(txt.splitlines()[-lines:])


@shared_task(bind=True)
def send_admin_email(self):
    """Celery task that emails the admin with recent server logs/status.

    Uses Django EMAIL settings (configured in settings.py). This is a demo
    notification that reads the project's `logs/django.log` and sends the last
    50 lines to the email address in `EMAIL_HOST_USER` or `DEFAULT_FROM_EMAIL`.
    """
    try:
        # Determine recipient (admin). Prefer EMAIL_HOST_USER, otherwise DEFAULT_FROM_EMAIL
        recipient = os.environ.get('ADMIN_EMAIL') or settings.EMAIL_HOST_USER or settings.DEFAULT_FROM_EMAIL
        if not recipient:
            logger.warning('No admin email configured; skipping notification')
            return {'status': 'no-recipient'}

        # Log path (relative to project root BASE_DIR)
        log_path = os.path.join(settings.BASE_DIR, 'logs', 'django.log')
        body = tail(log_path, lines=50)

        subject = f"[vxcloud] Server status / recent logs - {os.path.basename(log_path)}"

        send_mail(
            subject=subject,
            message=body,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[recipient],
            fail_silently=False,
        )

        logger.info('Sent admin notification email to %s', recipient)
        return {'status': 'sent', 'recipient': recipient}
    except Exception as exc:
        logger.exception('Failed to send admin email')
        raise self.retry(exc=exc, countdown=60, max_retries=3)
