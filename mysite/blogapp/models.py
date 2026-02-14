from django.db import models
from django.urls import reverse


class Author(models.Model):
    """
    Модель для создания сущности автора.
    """
    class Meta:
        ordering = ["name",]

    name = models.CharField(max_length=100)
    bio = models.TextField(null=False, blank=True)


class Category(models.Model):
    """
    Модель для создания сущности категории статей.
    """

    name = models.CharField(max_length=40)


class Tag(models.Model):
    """
    Модель для создания сущности тэгов.
    """

    name = models.CharField(max_length=20)


class Article(models.Model):
    """Модель для создания сущности статей."""

    title = models.CharField(max_length=200)
    content = models.TextField(null=False, blank=True)
    pub_date = models.DateTimeField(auto_now_add=True)
    author = models.ForeignKey(Author, on_delete=models.CASCADE, related_name="author")
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name="category")
    tags = models.ManyToManyField(Tag, related_name="tags")


    def get_absolute_url(self):
        return reverse("blogapp:article", kwargs={"pk":self.pk})
