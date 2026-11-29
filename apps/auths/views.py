from typing import Any

from rest_framework.decorators import action
from rest_framework.permissions import AllowAny
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.status import HTTP_201_CREATED, HTTP_200_OK
from rest_framework.viewsets import ViewSet
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenRefreshView

from apps.auths.serializers import RegisterSerializer, UserSerializer, LoginSerializer

ACCESS_TOKEN_HEADER = "X-Access-Token"
REFRESH_TOKEN_HEADER = "X-Refresh-Token"

class UserViewSet(ViewSet):
    @action(
        detail=False,
        methods = ['post'],
        permission_classes = [AllowAny],
    )
    def register(self, request: Request)-> Response:
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()

        return Response(
            UserSerializer(user).data,
            status=HTTP_201_CREATED,
        )
    
    @action(
            detail=False,
            methods = ['post'],
            permission_classes = [AllowAny],
        )
    def login(self, request: Request)-> Response:
            serializer = LoginSerializer(data=request.data)
            serializer.is_valid(raise_exception=True)

            user = serializer.validated_data('user')
            refresh = RefreshToken.for_user(user)

            return Response(
                UserSerializer(user).data,
                status=HTTP_200_OK,
                headers={
                     ACCESS_TOKEN_HEADER: str((refresh.access_token)),
                     REFRESH_TOKEN_HEADER: str(refresh),
                },
                )


    @action(
        detail=False,
        methods = ['get', 'patch'],
    )

    def me(self, request: Request)-> Response:
        user = request.user

        if request.method == 'PATCH':
             serializer = UserSerializer(
                  user,
                  data = request.data,
                  partial=True,
             )
             serializer.is_valid(raise_exception=True)
             user = serializer.save()

        return Response(
             UserSerializer(user).data,
             status=HTTP_200_OK,
        )

class HeaderTokenRefreshView(TokenRefreshView):
     permission_classes = [AllowAny]

     def post(
            self,
            request:Request,
            *args: Any,
            **kwargs: Any,
     ) -> Response:
            response = super().post(request, *args,**kwargs)
            access_token = response.data.pop("access", None)

            if access_token is not None:
                 response[ACCESS_TOKEN_HEADER] = access_token
            return response
