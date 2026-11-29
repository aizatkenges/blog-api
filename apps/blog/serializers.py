from rest_framework import serializers

from apps.blog.models import Category, Comment, Post, Tag

from apps.auths.models import User

class UserSummarySerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = (
            "id",
            "first_name",
            "last_name",
        )
        read_only_fields = fields

class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = (
            "id",
            "name",
            "slug",
        )
        read_only_fields = fields

class TagSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tag
        fields = (
            "id",
            "name",
            "slug",
        )
        read_only_fields = fields

class PostListSerializer(serializers.ModelSerializer):
    author = UserSummarySerializer(read_only = True)
    category = CategorySerializer(read_only=True)
    tags = TagSerializer(read_only = True)
    comments_count = serializers.IntegerField(
        read_only=True,
        default=0,
    )

    class Meta:
        model = Post
        fields = (
            "id",
            "title",
            "slug",
            "author",
            "category",
            "tags",
            "comments_count",
            "created_at",
        ) 
        read_only_fields = fields

class PostDetailSerializer(PostListSerializer):
    class Meta(PostListSerializer.Meta):
        fields = PostListSerializer.Meta.fields + (
            "body",
            "updated_at",
        )
        read_only_fields=fields

class PostWriteSerializer(serializers.ModelSerializer):
    class Meta:
        model=Post
        fields = (
            "title",
            "body",
            "category",
            "tags",
            "status",
        )

class CommentSerializer(serializers.ModelSerializer):
    author = UserSummarySerializer(read_only=True)

    class Meta:
        model = Comment
        fields = (
            "id",
            "author",
            "body",
            "created_at",
        )
        read_only_fields = fields

class CommentWriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Comment
        fields = ("body",)

