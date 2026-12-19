from django.contrib.auth.password_validation import validate_password
from django.db import transaction
from rest_framework import serializers

from .models import User
from apps.organizations.models import Organization, Membership
from django.contrib.auth import get_user_model


User = get_user_model()

class OwnerRegistrationSerializer(serializers.ModelSerializer):

    organization_name = serializers.CharField(
        max_length=255,
        write_only=True
        )

    password = serializers.CharField(
        write_only=True,
        validators=[validate_password]
    )

    class Meta:
        model = User
        fields = [
            "email",
            "password",
            "first_name",
            "last_name",
            "organization_name",
        ]

    @transaction.atomic
    def create(self, validated_data):

        organization_name = validated_data.pop("organization_name")
        password = validated_data.pop("password")

        user = User.objects.create_user(
            password=password,
            **validated_data
        )

        organization = Organization.objects.create(
            name=organization_name
        )

        Membership.objects.create(
            user=user,
            organization=organization,
            role=Membership.Role.OWNER
        )

        return user


class TenantRegistrationSerializer(serializers.ModelSerializer):

    password = serializers.CharField(
        write_only=True,
        min_length=8,
    )

    class Meta:
        model = User
        fields = [
            "email",
            "password",
        ]

    def validate_email(self, value):
        email = value.strip().lower()

        if User.objects.filter(email__iexact=email).exists():
            raise serializers.ValidationError(
                "An account with this email already exists."
            )

        return email

    def create(self, validated_data):
        return User.objects.create_user(
            email=validated_data["email"],
            password=validated_data["password"],
        )