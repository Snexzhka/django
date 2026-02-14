from keyword import kwlist

from django.db.models import Sum, Count
from django.shortcuts import render
from django.urls import reverse_lazy, reverse
from django.views.generic import ListView, DetailView
from rest_framework.viewsets import ModelViewSet
from django.contrib.syndication.views import Feed

from .models import Article
from .serializers import ArticleSerializers


class ArticleViewSet(ModelViewSet):
    queryset = (Article.objects.defer("content")
                .select_related("author", "category")
                .prefetch_related("tags").all()
                )
    serializer_class = ArticleSerializers



class ArticleListView(ListView):
    """
    Представление для получения списка статей.
    """

    queryset = (Article.objects.defer("content")
                .select_related("author", "category")
                .prefetch_related("tags")
                )


class ArticleDetailView(DetailView):
    model = Article


class LatestArticleFeed(Feed):
    title = "Blog articles (latest)"
    description = "Updates and addition blog articles"
    link = reverse_lazy('blogapp:article_list')


    def items(self):
        return (Article.objects
                .select_related("author", "category")
                .prefetch_related("tags")
                .order_by("-pub_date")
                )


    def item_title(self, item:Article):
        return item.title


    def item_description(self, item:Article):
        return item.content

