from django.shortcuts import render

# Create your views here.
from rest_framework import generics
from rest_framework.permissions import IsAuthenticated
from django.db import transaction

from apps.organizations.models import Membership

from .models import Tenancy, Tenant
from .serializers import TenancyAllocationSerializer, TenantSerializer , TenancyCheckoutSerializer


class TenantListCreateView(generics.ListCreateAPIView):

    serializer_class = TenantSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):

        return Tenant.objects.filter(
            organization__memberships__user=self.request.user,
            organization__memberships__is_active=True,
        ).select_related(
            "organization",
        ).distinct()

class TenancyAllocationView(generics.CreateAPIView):

    serializer_class = TenancyAllocationSerializer
    permission_classes = [IsAuthenticated]



class TenancyCheckoutView(generics.UpdateAPIView):

    serializer_class = TenancyCheckoutSerializer
    permission_classes = [IsAuthenticated]
    http_method_names = ["patch", "options"]

    def get_queryset(self):

        return Tenancy.objects.filter(
            tenant__organization__memberships__user=self.request.user,
            tenant__organization__memberships__is_active=True,
            tenant__organization__memberships__role__in=[
                Membership.Role.OWNER,
                Membership.Role.MANAGER,
            ],
        ).select_for_update()

    @transaction.atomic
    def update(self, request, *args, **kwargs):
        return super().update(request, *args, **kwargs)