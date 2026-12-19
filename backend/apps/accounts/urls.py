from django.urls import path
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from .views import OwnerRegistrationView, TenantRegistrationView


urlpatterns = [
    path(
        "register/",
        OwnerRegistrationView.as_view(),
        name="owner-register"
    ),
     path(
        "login/",
        TokenObtainPairView.as_view(),
        name="token-obtain-pair"
    ),

    path(
        "token/refresh/",
        TokenRefreshView.as_view(),
        name="token-refresh"
    ),
    path(
    "tenant/register/",
    TenantRegistrationView.as_view(),
    name="tenant-register",
),
]