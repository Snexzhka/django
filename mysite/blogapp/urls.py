from django.urls import path, include
from rest_framework.routers import DefaultRouter

from .views import (
    ArticleListView,
    ArticleViewSet,
    ArticleDetailView,
    LatestArticleFeed,
)


router = DefaultRouter()
router.register("articles", ArticleViewSet)


app_name = "blogapp"


urlpatterns = [
    path("api/", include(router.urls)),
    path('articles/', ArticleListView.as_view(), name="article_list"),
    path("article/<int:pk>/", ArticleDetailView.as_view(), name="article"),
    path("latest/feed/", LatestArticleFeed(), name="article-feed"),
]