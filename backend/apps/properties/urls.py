from django.urls import path

from .views import PropertyListCreateView, RoomListCreateView


urlpatterns = [
    path(
        "",
        PropertyListCreateView.as_view(),
        name="property-list-create"

    ),
     path("rooms/", RoomListCreateView.as_view(), name="room-list-create"),
]