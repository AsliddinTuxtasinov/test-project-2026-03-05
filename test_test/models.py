from django.db import models


class BaseModel(models.Model):
    # ex: ID , UUID
    created_time = models.DateTimeField(auto_now_add=True)

    class Meta:
        abstract = True


class Author(BaseModel):
    username = models.CharField(max_length=255)


class Book(BaseModel):
    name = models.CharField(max_length=255)


class AuthorBook(BaseModel):
    author = models.ForeignKey(to=Author, on_delete=models.CASCADE, related_name="author_book")
    book = models.ForeignKey(to=Book, on_delete=models.SET_NULL, blank=True, null=True, related_name="author_book")
