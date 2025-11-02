from django.core.management.base import BaseCommand
from core.tasks import ingest_customers_and_loans

class Command(BaseCommand):
    help = 'Trigger ingestion of initial excel data via celery'
    def add_arguments(self, parser):
        parser.add_argument('--customers', required=True)
        parser.add_argument('--loans', required=True)
    def handle(self, *args, **options):
        ingest_customers_and_loans.delay(options['customers'], options['loans'])
        self.stdout.write(self.style.SUCCESS('Triggered ingestion task'))