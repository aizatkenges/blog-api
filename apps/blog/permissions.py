from rest_framework.permissions import BasePermission, SAFE_METHODS
from rest_framework.request import Request
from rest_framework.views import APIView

from apps.blog.models import Post

class IsPostAuthorOrStaff(BasePermission):
    def has_object_permission(
            self, 
            request : Request,
            view : APIView,
            obj: object,
    ) -> bool:
        if request.method in SAFE_METHODS:
            return True

        is_author = obj.author_id == request.user.id

        if request.method == "DELETE":
            return is_author or request.user.is_staff

        return is_author
