import random
from django.core.management import BaseCommand
from django.db import transaction

from blogapp.models import Author, Article, Category, Tag


class Command(BaseCommand):
    @transaction.atomic
    def handle(self, *args, **options):
        self.stdout.write("Start created article")
        author = Author.objects.defer("bio").get(name="Pushkin")
        category = Category.objects.get(name="art")
        tags_for_article = Tag.objects.get(name="cats")
        # = Tag.objects.values_list("pk", flat=True)

        article, created = Article.objects.get_or_create(
            title="Skazki",
            content="For all people",
            author=author,
            category=category,

        )

        # for tag in tags:
        #     article.tags.add(tag)
        # article.save()


        article.tags.add(tags_for_article, )
        article.save()


        self.stdout.write("End created article")

