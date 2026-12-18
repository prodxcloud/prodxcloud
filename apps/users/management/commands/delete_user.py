from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from django.db import transaction
from apps.users.models import Organization
from apps.infrastructure.models import CloudOperation, Workspace
from apps.users.models import InstaNodeBox
from django.core.exceptions import ObjectDoesNotExist

User = get_user_model()

class Command(BaseCommand):
    help = 'Delete a user and all their related data (workspaces, operations, nodeboxes, etc.)'

    def add_arguments(self, parser):
        parser.add_argument('identifier', type=str, help='Email or username of the user to delete')
        parser.add_argument(
            '--yes', '--noinput', '--no-input',
            action='store_true',
            dest='yes',
            help='Skip the interactive confirmation prompt (for scripting/automation).',
        )

    def handle(self, *args, **options):
        identifier = options['identifier']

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

            # Confirm deletion (unless --yes/--noinput was supplied)
            if not options.get('yes'):
                confirm = input(f'Are you sure you want to delete user {user.email} and all their data? This action cannot be undone. (yes/no): ')
                if confirm.lower() != 'yes':
                    self.stdout.write(self.style.WARNING('Deletion cancelled'))
                    return

            with transaction.atomic():
                # Store email for final message
                user_email = user.email

                # Delete all CloudOperations for user's workspaces
                workspaces = Workspace.objects.filter(user=user)
                deleted_ops = CloudOperation.objects.filter(workspace__in=workspaces).delete()
                self.stdout.write(
                    self.style.SUCCESS(
                        f'Deleted {deleted_ops[0]} cloud operations for user {user_email}'
                    )
                )

                # Delete all workspaces
                deleted_workspaces = workspaces.delete()
                self.stdout.write(
                    self.style.SUCCESS(
                        f'Deleted {deleted_workspaces[0]} workspaces for user {user_email}'
                    )
                )

                # Delete all InstaNodeboxes
                deleted_nodes = InstaNodeBox.objects.filter(user=user).delete()
                self.stdout.write(
                    self.style.SUCCESS(
                        f'Deleted {deleted_nodes[0]} InstaNodebox instances for user {user_email}'
                    )
                )

                # Delete organization if it exists and has no other users
                try:
                    if user.organization:
                        org = user.organization
                        if org.users.count() <= 1:  # Only delete if this is the last user
                            org.delete()
                            self.stdout.write(
                                self.style.SUCCESS(f'Deleted organization for user {user_email}')
                            )
                except ObjectDoesNotExist:
                    pass

                # Finally, delete the user
                user.delete()
                self.stdout.write(
                    self.style.SUCCESS(f'Successfully deleted user {user_email}')
                )

        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f'Error processing request: {str(e)}')
            )
            return

        self.stdout.write(
            self.style.SUCCESS('Successfully completed all deletion operations')
        ) 