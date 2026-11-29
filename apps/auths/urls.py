from django.urls import path

from rest_framework.routers import DefaultRouter

from apps.auths.views import HeaderTokenRefreshView, UserViewSet

app_name = "auths"

router = DefaultRouter(trailing_slash=False)

router.register(
    "users",
    UserViewSet,
    basename="users",
)

urlpatterns = [
    *router.urls,
    path(
        "token/regresh",
        HeaderTokenRefreshView.as_view(),
        name="token-refresh",
    ),
]