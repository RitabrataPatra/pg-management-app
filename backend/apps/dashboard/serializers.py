from rest_framework import serializers


class OwnerDashboardSerializer(serializers.Serializer):
    total_properties = serializers.IntegerField()
    total_rooms = serializers.IntegerField()
    total_beds = serializers.IntegerField()
    occupied_beds = serializers.IntegerField()
    vacant_beds = serializers.IntegerField()
    active_tenants = serializers.IntegerField()
    pending_complaints = serializers.IntegerField()
    total_issued_invoices = serializers.IntegerField()
    unpaid_invoices = serializers.IntegerField()
    overdue_invoices = serializers.IntegerField()
    total_revenue_collected = serializers.DecimalField(
    max_digits=14,
    decimal_places=2,
    )


class TenantDashboardSerializer(serializers.Serializer):
    tenant_name = serializers.CharField()
    organization_name = serializers.CharField()
    room_number = serializers.CharField()
    room_type = serializers.CharField()
    monthly_rent = serializers.DecimalField(
        max_digits=10,
        decimal_places=2,
    )
    outstanding_balance = serializers.DecimalField(
        max_digits=14,
        decimal_places=2,
    )
    next_due_date = serializers.DateField(
        allow_null=True,
    )
    recent_payments = serializers.ListField()
    open_complaints = serializers.IntegerField()
    latest_announcements = serializers.ListField()