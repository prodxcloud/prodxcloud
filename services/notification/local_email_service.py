import logging
from typing import Dict, Optional
from datetime import datetime

logger = logging.getLogger(__name__)

try:
    # Prefer Django's send_mail when running inside the Django process
    from django.core.mail import send_mail
    from django.conf import settings
    _HAS_DJANGO_MAIL = True
except Exception:
    _HAS_DJANGO_MAIL = False


class EmailService:
    """Service for handling email notifications.

    In a running Django project this will use Django's `send_mail` which
    in turn uses settings.EMAIL_* configuration. When used outside Django
    it falls back to a simple in-memory mock implementation.
    """

    def __init__(self, smtp_config: Optional[Dict] = None):
        self.smtp_config = smtp_config or {
            'host': 'smtp.gmail.com',
            'port': 587,
            'username': 'ricksonspencer54@gmail.com',
            'password': '#MDSjjKLOi2001LSop'
        }
        self.sent_emails = {}
        self.templates = {}

    def send_email(self, to_email: str, subject: str, body: str, from_email: Optional[str] = None) -> Dict:
        """Send an email using Django's mail if available, otherwise mock."""
        try:
            if _HAS_DJANGO_MAIL:
                from_addr = from_email or settings.DEFAULT_FROM_EMAIL
                send_mail(subject=subject, message=body, from_email=from_addr, recipient_list=[to_email], fail_silently=False)
                status = 'sent'
            else:
                email_id = f"eml_{datetime.now().strftime('%Y%m%d%H%M%S')}"
                self.sent_emails[email_id] = {
                    'id': email_id,
                    'to': to_email,
                    'from': from_email or self.smtp_config['username'],
                    'subject': subject,
                    'body': body,
                    'status': 'sent',
                    'sent_at': datetime.now().isoformat()
                }
                status = 'mock-sent'

            return {
                'status': status,
                'to': to_email,
                'subject': subject,
            }
        except Exception as e:
            logger.error(f"Error sending email: {str(e)}")
            return {'error': str(e)}

    # The rest of class keeps the mock template helpers so tests or callers
    # using them still work. Keeping them minimal and compatible.
    def create_template(self, name: str, subject: str, body: str) -> Dict:
        template_id = f"tpl_{datetime.now().strftime('%Y%m%d%H%M%S')}"
        self.templates[template_id] = {'id': template_id, 'name': name, 'subject': subject, 'body': body, 'created_at': datetime.now().isoformat()}
        return {'status': 'success', 'template': self.templates[template_id]}

    def send_template_email(self, template_id: str, to_email: str, context: Dict) -> Dict:
        if template_id not in self.templates:
            return {'error': 'Template not found'}
        template = self.templates[template_id]
        subject = template['subject'].format(**context)
        body = template['body'].format(**context)
        return self.send_email(to_email, subject, body)
