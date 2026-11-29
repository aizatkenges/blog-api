from typing import Any

from rest_framework import serializers

from apps.auths.models import User

from django.contrib.auth.password_validation import(
    validate_password as validate_django_password,
)
from django.core.exceptions import ValidationError as DjangoValidationError

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = (
            "id"
,           "email",
            "first_name",
            "last_name",
        )
        read_only_fields = (
            "id",
            "email"
        )

class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(
        write_only=True,
        min_length=8,
    )

    class Meta:
        model = User
        fields = (
            "id"
,           "email",
            "first_name",
            "last_name",
            "password",
        )
        read_only_fields = ("id",)
        extra_kwargs = {
            "email": {"validators": []}
        }

    def vaildate_email(self, value: str)-> str:
        email = value.lower()

        if User.objects.filter(email__iexact=email).exists():
            raise serializers.ValidationError(
                "A user with this email already exists."
            )
        return email
    
    def validate_password(self, value: str) -> str:
        try:
            validate_django_password(value)
        except DjangoValidationError as error:
            raise serializers.ValidationError(self.error_messages) from error
        return value

    def create(self, validated_data: dict[str, Any]) -> User:
        return User.objects.create_user(**validated_data)


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)

    def validate(self, attrs: dict[str, Any]) -> dict[str,Any]:
        invalid_message = "Invalid email or password"
        email = attrs["email"].lower()

        user = User.objects.filter(email__iexact=email).first()

        if (
            user is None
            or not user.is_active
            or not user.check_password(attrs["password"])
        ):
            raise serializers.ValidationError(invalid_message)

        attrs["user"] = user
        return attrs