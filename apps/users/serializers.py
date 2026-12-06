from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from rest_framework import serializers


User = get_user_model()


class UserSerializer(serializers.ModelSerializer):

    roles = serializers.SlugRelatedField(
        source="groups",
        slug_field="name",
        many=True,
        read_only=True,
    )

    class Meta:
        model = User

        fields = [
            "id",
            "email",
            "first_name",
            "last_name",
            "is_email_verified",
            "roles",
            "date_joined",
        ]

        read_only_fields = fields


class RegisterSerializer(serializers.ModelSerializer):

    email = serializers.EmailField(max_length=254)

    password = serializers.CharField(
        write_only=True,
        trim_whitespace=False,
        max_length=128,
    )

    password_confirm = serializers.CharField(
        write_only=True,
        trim_whitespace=False,
        max_length=128,
    )

    class Meta:
        model = User

        fields = [
            "email",
            "first_name",
            "last_name",
            "password",
            "password_confirm",
        ]

    def validate_email(self, value):
        email = User.objects.normalize_email(value)

        if User.objects.filter(email__iexact=email).exists():
            raise serializers.ValidationError(
                "An account with this email already exists."
            )

        return email

    def validate(self, attrs):

        if attrs["password"] != attrs["password_confirm"]:
            raise serializers.ValidationError({
                "password_confirm": "Passwords do not match."
            })

        user = User(
            email=attrs["email"],
            first_name=attrs.get("first_name", ""),
            last_name=attrs.get("last_name", ""),
        )

        try:
            validate_password(attrs["password"], user=user)

        except ValidationError as exc:
            raise serializers.ValidationError({
                "password": exc.messages
            })

        return attrs

    def create(self, validated_data):

        validated_data.pop("password_confirm")

        try:
            with transaction.atomic():
                return User.objects.create_user(**validated_data)

        except IntegrityError:
            email = validated_data["email"]

            if User.objects.filter(email__iexact=email).exists():
                raise serializers.ValidationError({
                    "email": "An account with this email already exists."
                })

            raise

class UserUpdateSerializer(serializers.ModelSerializer):

    class Meta:
        model = User

        fields = [
            "first_name",
            "last_name",
        ]


class ChangePasswordSerializer(serializers.Serializer):

    old_password = serializers.CharField(
        write_only=True,
        trim_whitespace=False,
        max_length=128,
    )

    new_password = serializers.CharField(
        write_only=True,
        trim_whitespace=False,
        max_length=128,
    )

    new_password_confirm = serializers.CharField(
        write_only=True,
        trim_whitespace=False,
        max_length=128,
    )

    def validate_old_password(self, value):
        user = self.context["request"].user

        if not user.check_password(value):
            raise serializers.ValidationError(
                "Incorrect password."
            )

        return value

    def validate(self, attrs):
        user = self.context["request"].user

        if attrs["new_password"] != attrs["new_password_confirm"]:
            raise serializers.ValidationError({
                "new_password_confirm": "Passwords do not match."
            })

        if user.check_password(attrs["new_password"]):
            raise serializers.ValidationError({
                "new_password": "Choose a different password."
            })

        try:
            validate_password(attrs["new_password"], user=user)

        except ValidationError as exc:
            raise serializers.ValidationError({
                "new_password": exc.messages
            })

        return attrs

    def save(self):
        user = self.context["request"].user

        user.set_password(
            self.validated_data["new_password"]
        )

        user.save(update_fields=["password"])

        return user