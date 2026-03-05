from django.urls import path

from test_test.views import ListCreateBook

urlpatterns = [
    path("list-create", ListCreateBook.as_view())
]
