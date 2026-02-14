from django.core.management import BaseCommand
from django.db import transaction

from blogapp.models import Category


class Command(BaseCommand):
    @transaction.atomic
    def handle(self, *args, **options):
        self.stdout.write("Start created category")

        info = [
            "scientific", "journalistic", "official business", "art"
        ]

        category = [
            Category(name=name)
        for name in info
        ]

        Category.objects.bulk_create(category)

        self.stdout.write("End created category")