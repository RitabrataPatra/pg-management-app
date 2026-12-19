from django.db.migrations import serializer
from django.shortcuts import render

# Create your views here.

from django.db.models import Q

from rest_framework import generics
from rest_framework.permissions import IsAuthenticated

from apps.organizations.models import Membership
from apps.tenants.models import Tenant
from .models import Announcement
from .serializers import AnnouncementSerializer, TenantAnnouncementSerializer
from .serializers import AnnouncementPublishSerializer

from django.db import transaction

from apps.tenants.models import Tenant
from apps.notifications.models import Notification
from apps.notifications.services import create_notification

class AnnouncementListCreateView(generics.ListCreateAPIView):

    serializer_class = AnnouncementSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user

        memberships = Membership.objects.filter(
            user=user,
            is_active=True,
        )

        management_memberships = memberships.filter(
            role__in=[
                Membership.Role.OWNER,
                Membership.Role.MANAGER,
            ]
        )

        return Announcement.objects.filter(
            Q(
                organization__in=memberships.values("organization")
            ),
            Q(is_published=True)
            | Q(
                organization__in=management_memberships.values(
                    "organization"
                )
            ),
        ).select_related(
            "organization",
            "created_by",
        ).distinct().order_by("-created_at")

class AnnouncementPublishView(generics.UpdateAPIView):

    serializer_class = AnnouncementPublishSerializer
    permission_classes = [IsAuthenticated]
    http_method_names = ["patch", "options"]

    def get_queryset(self):
        return Announcement.objects.filter(
            organization__memberships__user=self.request.user,
            organization__memberships__is_active=True,
            organization__memberships__role__in=[
                Membership.Role.OWNER,
                Membership.Role.MANAGER,
            ],
        ).distinct()
    def perform_update(self, serializer):
        announcement = serializer.save()

        tenants = list(
        Tenant.objects.filter(
            organization=announcement.organization,
            is_active=True,
            user__isnull=False,
        ).select_related("user")
    )
    

        def send_notifications():
            for tenant in tenants:
                create_notification(
                recipient=tenant.user,
                organization=announcement.organization,
                notification_type=Notification.Type.ANNOUNCEMENT,
                title="New PG announcement",
                message=announcement.title,
            )

        transaction.on_commit(send_notifications)

class TenantAnnouncementListView(generics.ListAPIView):
    serializer_class = TenantAnnouncementSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        tenant = Tenant.objects.filter(
            user=self.request.user
        ).first()

        if not tenant:
            return Announcement.objects.none()

        return Announcement.objects.filter(
            organization=tenant.organization,
            is_published=True,
        ).order_by("-published_at")
