from django.urls import path

from .views import TenantListCreateView , TenancyAllocationView , TenancyCheckoutView

from .views import PublicOrganizationListView

from .views import JoiningRequestCreateView

from .views import OwnerJoiningRequestListView

from .views import JoiningRequestReviewView
from .views import TenantSelfProfileView
from .views import TenantSelfTenancyView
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

    path(
    "organizations/",
    PublicOrganizationListView.as_view(),
    name="public-organization-list"
    ),

    path(
    "join-requests/",
    JoiningRequestCreateView.as_view(),
    name="joining-request-create"
    ),

    path(
    "join-requests/received/",
    OwnerJoiningRequestListView.as_view(),
    name="owner-joining-request-list"
    ),
    path(
    "join-requests/<int:pk>/review/",
    JoiningRequestReviewView.as_view(),
    name="joining-request-review"
    ),
    path(
    "me/",
    TenantSelfProfileView.as_view(),
    name="tenant-self-profile"
    ),
    path(
    "me/tenancies/",
    TenantSelfTenancyView.as_view(),
    name="tenant-self-tenancies"
    ),
]