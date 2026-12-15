from django.urls import path

from .views import ComplaintDetailView, ComplaintListCreateView, ComplaintStatusUpdateView


urlpatterns = [
    path("", ComplaintListCreateView.as_view(), name="complaint-list-create"),
    path(
    "<int:pk>/status/",
    ComplaintStatusUpdateView.as_view(),
    name="complaint-status-update",
    ),
    path(
    "<int:pk>/",
    ComplaintDetailView.as_view(),
    name="complaint-detail",
),
]