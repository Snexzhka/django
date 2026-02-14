from django.db import models
from django.urls import reverse


class News(models.Model):
    class Meta:
        verbose_name = "new"
        verbose_name_plural = "news"

    title = models.CharField(max_length=100)
    description = models.TextField(null=True, blank=True)
    published_at = models.DateTimeField(null=True, blank=True)


    def get_absolute_url(self):
        return reverse("newsapp:new", kwargs={"pk":self.pk})
