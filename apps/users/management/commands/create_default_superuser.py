"""
Django management command to create a default superuser if it doesn't exist.

This command checks if a superuser with the specified email exists,
and if not, creates one with the predefined credentials.

Usage:
    python manage.py create_default_superuser

Note:
    This command is typically used during initial setup or deployment
    to ensure there's always at least one superuser in the system.
"""

import logging
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from django.db.utils import IntegrityError

logger = logging.getLogger(__name__)

class Command(BaseCommand):
    help = 'Create a default superuser if not exists'

    def handle(self, *args, **kwargs):
        User = get_user_model()
        email = 'cybersecurityofficer@prodxcloud.com'
        username = email.split('@')[0]  # Use the part before @ as username
        
        try:
            if not User.objects.filter(email=email).exists():
                logger.info(f"Creating default superuser with email: {email}")
                User.objects.create_superuser(
                    username=username,
                    email=email,
                    password='Prodx@!123456789',
                    is_active=True,
                    is_verified=True
                )
                success_msg = 'Successfully created superuser'
                logger.info(success_msg)
                self.stdout.write(self.style.SUCCESS(success_msg))
            else:
                warning_msg = f'Superuser with email {email} already exists'
                logger.warning(warning_msg)
                self.stdout.write(self.style.WARNING(warning_msg))
                
        except IntegrityError as e:
            error_msg = f'Database integrity error while creating superuser: {e}'
            logger.error(error_msg)
            self.stdout.write(self.style.ERROR(error_msg))
        except Exception as e:
            error_msg = f'Unexpected error while creating superuser: {e}'
            logger.error(error_msg)
            self.stdout.write(self.style.ERROR(error_msg)) 