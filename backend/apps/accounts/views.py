from django.shortcuts import render

# Create your views here.

from rest_framework import generics
from rest_framework.permissions import AllowAny

from .serializers import OwnerRegistrationSerializer


class OwnerRegistrationView(generics.CreateAPIView):

    serializer_class = OwnerRegistrationSerializer
    permission_classes = [AllowAny]
