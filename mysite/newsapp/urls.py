from django.urls import path, include

from .views import (
    NewsList,
    NewsDetail,
    LatestNewsFeed,
)

app_name = "newsapp"


urlpatterns = [
    path("news/", NewsList.as_view(), name="news"),
    path("new/<int:pk>/", NewsDetail.as_view(), name="new"),
    path("news/feed/", LatestNewsFeed(), name="news-feed"),
]