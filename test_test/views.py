from rest_framework import generics, permissions, serializers

from test_test.models import Author, Book, AuthorBook


class AuthorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Author
        fields = ["username"]


class BookSerializer(serializers.ModelSerializer):
    class Meta:
        model = Book
        fields = ["name"]

    def to_representation(self, instance):
        rep = super().to_representation(instance)

        author_book_objs = instance.author_book.all()
        if author_book_objs:
            rep.update({
                "author_book": AuthorBookSerializer(author_book_objs, many=True).data
            })

        return rep


class AuthorBookSerializer(serializers.ModelSerializer):
    class Meta:
        model = AuthorBook
        fields = ["author"]

    def to_representation(self, instance):
        rep = super().to_representation(instance)

        rep.update({
            "author": AuthorSerializer(instance.author).data
        })

        return rep


class CreateBookSerializer(serializers.Serializer):
    author = AuthorSerializer()
    book = BookSerializer()

    def create(self, validated_data):
        author_data = validated_data.get("author")
        book_data = validated_data.get("book")

        author, created = Author.objects.get_or_create(**author_data)
        book, created = Book.objects.get_or_create(**book_data)

        author_book, _ = AuthorBook.objects.get_or_create(author=author, book=book)
        return author_book


class ListBookSerializer(serializers.ModelSerializer):
    class Meta:
        model = Book
        fields = ["name"]

    def to_representation(self, instance):
        rep = super().to_representation(instance)

        author_book_objs = instance.author_book.all()
        if author_book_objs:
            rep.update({
                "author_book": AuthorBookSerializer(author_book_objs, many=True).data
            })

        return rep


# class RetrieveUpdateDestroyBookSerializer(serializers.ModelSerializer):
#     pass


# book -> CRUD
class ListCreateBook(generics.ListCreateAPIView):
    queryset = Book.objects.all().prefetch_related("author_book", "author_book__author")
    serializer_class = ListBookSerializer
    create_serializer_class = CreateBookSerializer
    # permission_classes = [permissions.IsAuthenticated]

    def get_serializer_class(self):
        if self.request.method == "POST":
            return self.create_serializer_class

        return self.serializer_class


# class RetrieveUpdateDestroyBook(generics.RetrieveUpdateDestroyAPIView):
#     serializer_class = None
#     permission_classes = [permissions.IsAuthenticated]
#     http_method_names = ["get", "patch", "delete"]
#
#     lookup_url_kwarg = ""
