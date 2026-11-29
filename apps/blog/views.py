from django.db.models import Count, Q, QuerySet
from django.http import Http404
from django.shortcuts import get_object_or_404
from django.core.cache import cache

from rest_framework.decorators import action
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.status import  HTTP_201_CREATED, HTTP_204_NO_CONTENT
from rest_framework.viewsets import ViewSet

from apps.blog.models import Category, Comment, Tag, Post
from apps.blog.pagination import PostPagination
from apps.blog.permissions import IsPostAuthorOrStaff
from apps.blog.tasks import send_new_comment_email

from apps.blog.serializers import (
    CategorySerializer,
    CommentSerializer,
    CommentWriteSerializer,
    PostDetailSerializer,
    PostWriteSerializer,
    PostListSerializer,
    TagSerializer,
)
from apps.blog.utils import build_unique_post_slug


CACHE_TIMEOUT = 10 * 60
CATEGORIES_CACHE_KEY = "categories"
TAGS_CACHE_KEY = "tags"

class CategoryViewSet(ViewSet):
    permission_classes=[AllowAny]
    def list(self, request:Request)-> Response:
        data = cache.get(CATEGORIES_CACHE_KEY)

        if data is None:
            categories = Category.objects.order_by("name")
            serializer = CategorySerializer(categories, many=True)
            data = list(serializer.data)
            cache.set(
                CATEGORIES_CACHE_KEY,
                data,
                CACHE_TIMEOUT,
            )

        return Response(data)

class TagViewSet(ViewSet):
    permission_classes=[AllowAny]
    def list(self, request:Request)-> Response:
        data = cache.get(TAGS_CACHE_KEY)
        if data is None:
            tags  = Tag.objects.order_by("name")
            serializer = TagSerializer(tags, many=True)
            data = list(serializer.data)
            cache.set(
                TAGS_CACHE_KEY,
                data,
                CACHE_TIMEOUT,
            )
        
        return Response(data)

class PostLookupMixin:
    request: Request
    def _post_queryset(self)-> QuerySet[Post]:
        return (
            Post.objects.select_related(
                "author",
                "category",
            )
            .prefetch_related("tags")
            .annotate(
                comments_count = Count(
                    "comment", distinct=True,
                )
            )
        )
    def _get_post(
            self,
            pk: str | int | None,
            *,
            published_only: bool = False,
            staff_can_see_drafts: bool = False,
    )-> Post:
        try:
            post_id = int(pk)
        except (TypeError, ValueError) as error:
            raise Http404("Post not found") from error

        queryset = self._post_queryset()

        if published_only:
            queryset = queryset.filter(status = Post.Status.PUBLISHED)
        elif staff_can_see_drafts and self.request.user.is_staff:
            pass
        elif self.request.user.is_authenticated:
            queryset = queryset.filter(
                Q(status=Post.Status.PUBLISHED)
                | Q(author=self.request.user)
            )
        else:
            queryset = queryset.filter(status = Post.Status.PUBLISHED)

        return get_object_or_404(queryset, pk=post_id)

class PostViewSet(PostLookupMixin, ViewSet):
    def get_permissions(self) -> list:
        public_action = self.action in {
            "list",
            "retrieve",
        } or (
            self.action == "comments"
            and self.request.method == "GET"
        )

        permission_classes = (
            [AllowAny]
            if public_action
            else [IsAuthenticated, IsPostAuthorOrStaff]
        )

        return [
            permission()
            for permission in permission_classes
        ]

    def list(self, request: Request) -> Response:
        posts = (
            self._post_queryset()
            .filter(status=Post.Status.PUBLISHED)
            .order_by("-created_at", "-id")
        )

        category_slug = request.query_params.get("category")
        if category_slug:
            posts = posts.filter(category__slug=category_slug)

        paginator = PostPagination()
        page = paginator.paginate_queryset(
            posts,
            request,
            view=self,
        )
        serializer = PostListSerializer(page, many=True)

        return paginator.get_paginated_response(serializer.data)
    
    def retrieve(
            self,
            request: Request,
            pk: str | None = None,  
    ) -> Response:
        post = self._get_post(pk)
        serializer = PostDetailSerializer(post)
        return Response(serializer.data)

    def create(self, request: Request) -> Response:
        serializer = PostWriteSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        slug = build_unique_post_slug(
            serializer.validated_data(["title"])
        )
        post = serializer.save(
            author = request.user,
            slug=slug,
        )
        post = self._get_post(post.pk)

        return Response(
            PostDetailSerializer(post).data,
            status=HTTP_201_CREATED,
        )

    def partial_update(
            self,
            request: Request,
            pk: str | None = None,
        ) -> Response:
        post = self._get_post(pk)
        self.check_object_permissions(request, post)

        serializer = PostWriteSerializer(
            post,
            data=request.data,
            partial=True,
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(
            PostDetailSerializer(post).data,
            )
    
    def destroy(
        self, 
        request: Request,
        pk: str | None = None,
    ) -> Response:
            post = self._get_post(
                pk,
                staff_can_see_drafts=True,
            )
            self.check_object_permissions(request, post)
            post.delete()
    
            return Response(status=HTTP_201_CREATED)

    @action(
        detail=True,
        methods=['get', 'post'],
        url_path="comments",
    )
    def comments(
        self,
        request: Request,
        pk: str | None = None,
    ) -> Response:
        post = self._get_post(
            pk,
            published_only=True,
        )

        if request.method == "GET":
            comments = (
                Comment.objects.filter(post=post)
                .select_related("author")
                .order_by("created_at", "id")
            )
            serializer = CommentSerializer(
                comments,
                many=True,
            )
            return Response(serializer.data)
        serializer = CommentWriteSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        comment = serializer.save(
            post=post,
            author=request.user,
        )
        if comment.author_id != post.author_id:
            send_new_comment_email.delay(comment.id)
            
        return Response(
            CommentSerializer(comment).data,
            status=HTTP_201_CREATED,
        )

