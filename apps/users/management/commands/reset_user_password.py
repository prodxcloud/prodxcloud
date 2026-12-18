"""
Management command to reset a user's password.

Usage:
    python manage.py reset_user_password joelwembo@outlook.com 'QA#@9811appsTR'

Arguments:
    identifier: Email or username of the user to reset password for
    password: New password to set
"""
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model

User = get_user_model()

class Command(BaseCommand):
    help = 'Reset a user\'s password given their email or username and a new password.'

    def add_arguments(self, parser):
        parser.add_argument('identifier', type=str, help='Email or username of the user')
        parser.add_argument('password', type=str, help='The new password to set')

    def handle(self, *args, **options):
        identifier = options['identifier']
        new_password = options['password']

        try:
            # Try to get user by email first, then username
            user = User.objects.filter(
                email=identifier
            ).first() or User.objects.filter(
                username=identifier
            ).first()

            if not user:
                self.stdout.write(
                    self.style.ERROR(f'User with email/username {identifier} not found')
                )
                return

            user.set_password(new_password)
            user.save()

            self.stdout.write(
                self.style.SUCCESS(f'Successfully reset password for user: {user.email} ({user.username})')
            )

        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f'An error occurred: {str(e)}')
            )
