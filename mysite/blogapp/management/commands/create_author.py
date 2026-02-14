from django.core.management import BaseCommand
from django.db import transaction

from blogapp.models import Author

class Command(BaseCommand):
    @transaction.atomic
    def handle(self, *args, **options):
        self.stdout.write("Start created authors")
        info = [
            "Pushkin", "Lermontov", "Turgenev", "Tolstoy"
        ]

        authors = [
            Author(name=name)
            for name in info

        ]

        Author.objects.bulk_create(authors)
        self.stdout.write("End of created authors")