from django.contrib.sitemaps import Sitemap

from .models import News


class NewSitemap(Sitemap):
    changefreq = "never"
    priority = 0.5

    def items(self):
        return News.objects.filter(published_at__isnull=False).order_by("-published_at")

    def lastmod(self, obj:News):
        return obj.published_at