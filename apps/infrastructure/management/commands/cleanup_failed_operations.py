from django.core.management.base import BaseCommand
from apps.infrastructure.models import CloudOperation

class Command(BaseCommand):
    help = 'Delete all failed cloud operations.'

    def handle(self, *args, **options):
        failed_ops = CloudOperation.objects.filter(status='FAILED')
        count = failed_ops.count()
        failed_ops.delete()
        self.stdout.write(self.style.SUCCESS(f'Deleted {count} failed cloud operations.')) 