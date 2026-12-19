from .models import Notification


def create_notification(
    recipient,
    organization,
    notification_type,
    title,
    message,
):
    return Notification.objects.create(
        recipient=recipient,
        organization=organization,
        notification_type=notification_type,
        title=title,
        message=message,
    )