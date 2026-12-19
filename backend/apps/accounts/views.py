from django.shortcuts import render

# Create your views here.

from rest_framework import generics
from rest_framework.permissions import AllowAny
from rest_framework.permissions import IsAuthenticated

from apps.billing.models import Invoice
from apps.billing.serializers import TenantInvoiceSerializer

from .serializers import OwnerRegistrationSerializer

from .serializers import TenantRegistrationSerializer


class OwnerRegistrationView(generics.CreateAPIView):

    serializer_class = OwnerRegistrationSerializer
    permission_classes = [AllowAny]
class TenantRegistrationView(generics.CreateAPIView):

    serializer_class = TenantRegistrationSerializer
    permission_classes = [AllowAny]


