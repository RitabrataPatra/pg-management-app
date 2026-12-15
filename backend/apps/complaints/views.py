from django.shortcuts import render

# Create your views here.
from rest_framework import generics
from rest_framework.permissions import IsAuthenticated

from apps.organizations.models import Membership
from .models import Complaint
from .serializers import ComplaintSerializer
from .serializers import ComplaintStatusSerializer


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