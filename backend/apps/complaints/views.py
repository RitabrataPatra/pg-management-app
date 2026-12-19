# from django.core.mail import message
from django.db.migrations import serializer
from django.shortcuts import render

# Create your views here.
from rest_framework import generics
from rest_framework.permissions import IsAuthenticated

from apps.organizations.models import Membership
from .models import Complaint
from .serializers import ComplaintSerializer, TenantComplaintSerializer
from .serializers import ComplaintStatusSerializer
from django.db import transaction

from apps.organizations.models import Membership
from apps.notifications.models import Notification
from apps.notifications.services import create_notification

class ComplaintListCreateView(generics.ListCreateAPIView):

    serializer_class = ComplaintSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Complaint.objects.filter(
            tenancy__tenant__organization__memberships__user=self.request.user,
            tenancy__tenant__organization__memberships__is_active=True,
        ).select_related(
            "tenancy",
            "tenancy__tenant",
            "tenancy__room",
        ).distinct().order_by("-created_at")

class ComplaintStatusUpdateView(generics.UpdateAPIView):

    serializer_class = ComplaintStatusSerializer
    permission_classes = [IsAuthenticated]
    http_method_names = ["patch", "options"]

    def get_queryset(self):
        return Complaint.objects.filter(
            tenancy__tenant__organization__memberships__user=self.request.user,
            tenancy__tenant__organization__memberships__is_active=True,
            tenancy__tenant__organization__memberships__role__in=[
                Membership.Role.OWNER,
                Membership.Role.MANAGER,
            ],
        ).distinct()
    def perform_update(self, serializer):
        complaint = serializer.save()

        tenant_user = complaint.tenancy.tenant.user

        if not tenant_user:
            return

        new_status = complaint.status

        title = "Complaint status updated"
        message = (
        f"Your complaint '{complaint.title}' "
        f"has been marked as {new_status.replace('_', ' ').lower()}."
        )

        transaction.on_commit(
            lambda: create_notification(
            recipient=tenant_user,
            organization=complaint.tenancy.tenant.organization,
            notification_type=Notification.Type.COMPLAINT,
            title=title,
            message=message,
        )
    )

class ComplaintDetailView(generics.RetrieveAPIView):

    serializer_class = ComplaintSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Complaint.objects.filter(
            tenancy__tenant__organization__memberships__user=self.request.user,
            tenancy__tenant__organization__memberships__is_active=True,
        ).select_related(
            "tenancy",
            "tenancy__tenant",
            "tenancy__room",
        ).distinct()

class TenantComplaintListCreateView(generics.ListCreateAPIView):
    serializer_class = TenantComplaintSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Complaint.objects.filter(
            tenancy__tenant__user=self.request.user
        ).select_related(
            "tenancy",
            "tenancy__room",
        ).order_by("-created_at")

    def perform_create(self, serializer):
        complaint = serializer.save()

        memberships = Membership.objects.filter(
        organization=complaint.tenancy.tenant.organization,
        is_active=True,
        role__in=[
            Membership.Role.OWNER,
            Membership.Role.MANAGER,
        ],
        ).select_related("user")

        recipients = [membership.user for membership in memberships]

        def send_notifications():
            for recipient in recipients:
                create_notification(
                recipient=recipient,
                organization=complaint.tenancy.tenant.organization,
                notification_type=Notification.Type.COMPLAINT,
                title="New tenant complaint",
                message=complaint.title,
            )

        transaction.on_commit(send_notifications)