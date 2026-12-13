from django.contrib.auth.password_validation import validate_password
from django.db import transaction
from rest_framework import serializers

from .models import User
from apps.organizations.models import Organization, Membership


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