from django.db import transaction
from django.utils import timezone
from rest_framework.exceptions import ValidationError

from .models import JoiningRequest, Tenant
from apps.notifications.services import create_notification
from apps.notifications.models import Notification

@transaction.atomic
def review_joining_request(joining_request_id, reviewer_membership, status):

    joining_request = JoiningRequest.objects.select_for_update().get(
        id=joining_request_id
    )

    if joining_request.status != JoiningRequest.Status.PENDING:
        raise ValidationError(
            "This joining request has already been reviewed."
        )

    if status == JoiningRequest.Status.APPROVED:

        user = joining_request.user

        # Prevent an account from being linked to multiple tenant profiles.
        if Tenant.objects.filter(user=user).exists():
            raise ValidationError(
                "This user is already linked to a tenant profile."
            )

        # Find the existing tenant profile using the registered email.
        matching_tenants = Tenant.objects.select_for_update().filter(
            organization=joining_request.organization,
            email__iexact=user.email,
            user__isnull=True,
        )

        if matching_tenants.count() == 0:
            raise ValidationError(
                "No unlinked tenant profile matches this user's email "
                "in this organization. Create or update the tenant profile first."
            )

        if matching_tenants.count() > 1:
            raise ValidationError(
                "Multiple tenant profiles match this email. "
                "Please resolve the duplicate profiles first."
            )

        tenant = matching_tenants.first()
        tenant.user = user
        tenant.save(update_fields=["user"])

    joining_request.status = status
    joining_request.reviewed_by = reviewer_membership
    joining_request.reviewed_at = timezone.now()
    joining_request.save(
        update_fields=["status", "reviewed_by", "reviewed_at"]
    )
    if status == JoiningRequest.Status.APPROVED:
        title = "PG joining request approved"
        message = (
        f"Your request to join "
        f"{joining_request.organization.name} has been approved."
        )
    else:
        title = "PG joining request rejected"
        message = (
        f"Your request to join "
        f"{joining_request.organization.name} has been rejected."
        )

    transaction.on_commit(
    lambda: create_notification(
        recipient=joining_request.user,
        organization=joining_request.organization,
        notification_type=Notification.Type.JOINING_REQUEST,
        title=title,
        message=message,
    )
    )

    return joining_request