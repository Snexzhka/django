from django.contrib.syndication.views import Feed
from django.shortcuts import render
from django.urls import reverse_lazy, reverse
from django.views.generic import ListView, DetailView

from .models import News


class NewsList(ListView):
    queryset = (News.objects
                .filter(published_at__isnull=False)
                .order_by("-published_at")
                )


class NewsDetail(DetailView):
    model = News


class LatestNewsFeed(Feed):
    title = "Blog articles (latest)"
    description = "Updates and addition blog articles"
    link = reverse_lazy("newsapp:news")


    def items(self):
        return (News.objects
            .filter(published_at__isnull=False)
            .order_by("-published_at")[:5]
            )


    def item_title(self, item:News):
        return item.title


    def item_description(self, item:News):
        return item.description[:200]


    # def item_link(self, item:News):
    #     return reverse("newsapp:new", kwargs={"pk":item.pk})




