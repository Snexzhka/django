from django.core.management import BaseCommand
from django.db import transaction

from blogapp.models import Tag


class Command(BaseCommand):
    @transaction.atomic
    def handle(self, *args, **options):

        self.stdout.write("Start created tags")

        info = [
            "cats", "smart thoughts", "help", "thoughts of the day", "new idea", "exclusive"
        ]

        tags = [
            Tag(name=name)
            for name in info
        ]

        Tag.objects.bulk_create(tags)

        self.stdout.write("End created tags")