from django.urls import path

from .views import TenantListCreateView , TenancyAllocationView , TenancyCheckoutView


urlpatterns = [
    path("", TenantListCreateView.as_view(), name="tenant-list-create"),

    path(
    "allocate/",
    TenancyAllocationView.as_view(),
    name="tenancy-allocate",
    ),

    path(
    "tenancies/<int:pk>/checkout/",
    TenancyCheckoutView.as_view(),
    name="tenancy-checkout",
    ),
]