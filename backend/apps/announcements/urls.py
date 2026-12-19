from django.urls import path

from .views import AnnouncementListCreateView, AnnouncementPublishView, TenantAnnouncementListView


urlpatterns = [
    path(
        "",
        AnnouncementListCreateView.as_view(),
        name="announcement-list-create",
    ),
    path(
    "<int:pk>/publish/",
    AnnouncementPublishView.as_view(),
    name="announcement-publish",
    ),
    path(
    "my-announcements/",
    TenantAnnouncementListView.as_view(),
    name="tenant-announcement-list"
),
]