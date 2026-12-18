from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model

User = get_user_model()

class Command(BaseCommand):
    help = 'Deactivate a user account by email or username.'

    def add_arguments(self, parser):
        parser.add_argument('identifier', type=str, help='Email or username of the user to deactivate')

    def handle(self, *args, **options):
        identifier = options['identifier']
        user = User.objects.filter(email=identifier).first() or User.objects.filter(username=identifier).first()
        if not user:
            self.stdout.write(self.style.ERROR(f'User {identifier} not found'))
            return
        user.is_active = False
        user.save()
        self.stdout.write(self.style.SUCCESS(f'Deactivated user {user.email}')) 