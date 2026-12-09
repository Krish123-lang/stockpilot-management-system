from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models

from common.models import TimeStampedModel, UUIDModel


class InventoryBalance(UUIDModel, TimeStampedModel):
    organization = models.ForeignKey(
        "organizations.Organization", on_delete=models.CASCADE, related_name="balances"
    )
    variant = models.ForeignKey(
        "products.ProductVariant", on_delete=models.PROTECT, related_name="balances"
    )
    warehouse = models.ForeignKey(
        "warehouses.Warehouse", on_delete=models.PROTECT, related_name="balances"
    )
    location = models.ForeignKey(
        "warehouses.StorageLocation", on_delete=models.PROTECT, related_name="balances"
    )
    on_hand = models.DecimalField(
        max_digits=18, decimal_places=4, default=0, validators=[MinValueValidator(0)]
    )
    reserved = models.DecimalField(
        max_digits=18, decimal_places=4, default=0, validators=[MinValueValidator(0)]
    )
    damaged = models.DecimalField(
        max_digits=18, decimal_places=4, default=0, validators=[MinValueValidator(0)]
    )
    average_cost = models.DecimalField(
        max_digits=18, decimal_places=2, default=0, validators=[MinValueValidator(0)]
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["organization", "variant", "warehouse", "location"],
                name="uniq_balance_per_location",
            ),
            models.CheckConstraint(
                condition=models.Q(on_hand__gte=0), name="balance_on_hand_non_negative"
            ),
            models.CheckConstraint(
                condition=models.Q(reserved__gte=0), name="balance_reserved_non_negative"
            ),
            models.CheckConstraint(
                condition=models.Q(damaged__gte=0), name="balance_damaged_non_negative"
            ),
            models.CheckConstraint(
                condition=models.Q(reserved__lte=models.F("on_hand")),
                name="balance_reserved_within_on_hand",
            ),
        ]
        indexes = [models.Index(fields=["organization", "variant"])]

    @property
    def available(self):
        return self.on_hand - self.reserved

    def __str__(self):
        return f"{self.variant.sku} @ {self.warehouse.code}/{self.location.code}"


class ReorderSuggestion(UUIDModel, TimeStampedModel):
    organization = models.ForeignKey(
        "organizations.Organization", on_delete=models.CASCADE, related_name="reorder_suggestions"
    )
    variant = models.ForeignKey(
        "products.ProductVariant", on_delete=models.PROTECT, related_name="reorder_suggestions"
    )
    warehouse = models.ForeignKey(
        "warehouses.Warehouse", on_delete=models.PROTECT, related_name="reorder_suggestions"
    )
    location = models.ForeignKey(
        "warehouses.StorageLocation", on_delete=models.PROTECT, related_name="reorder_suggestions"
    )
    available = models.DecimalField(max_digits=18, decimal_places=4, default=0)
    average_daily_demand = models.DecimalField(max_digits=18, decimal_places=4, default=0)
    daily_demand_window_days = models.PositiveIntegerField(default=30)
    lead_time_days = models.PositiveIntegerField(default=0)
    safety_stock = models.DecimalField(max_digits=18, decimal_places=4, default=0)
    reorder_point = models.DecimalField(max_digits=18, decimal_places=4, default=0)
    incoming_quantity = models.DecimalField(max_digits=18, decimal_places=4, default=0)
    suggested_order_quantity = models.DecimalField(max_digits=18, decimal_places=4, default=0)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["organization", "variant", "warehouse", "location"],
                name="uniq_reorder_suggestion_location",
            )
        ]
        indexes = [models.Index(fields=["organization", "created_at"])]


class StockMovement(UUIDModel, TimeStampedModel):
    TYPE_RECEIPT = "receipt"
    TYPE_ISSUE = "issue"
    TYPE_ADJUSTMENT_IN = "adjustment_in"
    TYPE_ADJUSTMENT_OUT = "adjustment_out"
    TYPE_TRANSFER_OUT = "transfer_out"
    TYPE_TRANSFER_IN = "transfer_in"
    TYPE_RESERVE = "reserve"
    TYPE_RELEASE = "release"
    TYPE_DAMAGE_IN = "damage_in"
    TYPE_DAMAGE_OUT = "damage_out"
    TYPE_CHOICES = [
        (TYPE_RECEIPT, "Receipt"),
        (TYPE_ISSUE, "Issue"),
        (TYPE_ADJUSTMENT_IN, "Adjustment in"),
        (TYPE_ADJUSTMENT_OUT, "Adjustment out"),
        (TYPE_TRANSFER_OUT, "Transfer out"),
        (TYPE_TRANSFER_IN, "Transfer in"),
        (TYPE_RESERVE, "Reserve"),
        (TYPE_RELEASE, "Release"),
        (TYPE_DAMAGE_IN, "Damage in"),
        (TYPE_DAMAGE_OUT, "Damage out"),
    ]

    organization = models.ForeignKey(
        "organizations.Organization", on_delete=models.CASCADE, related_name="movements"
    )
    variant = models.ForeignKey(
        "products.ProductVariant", on_delete=models.PROTECT, related_name="movements"
    )
    warehouse = models.ForeignKey(
        "warehouses.Warehouse", on_delete=models.PROTECT, related_name="movements"
    )
    location = models.ForeignKey(
        "warehouses.StorageLocation", on_delete=models.PROTECT, related_name="movements"
    )
    movement_type = models.CharField(max_length=30, choices=TYPE_CHOICES)
    quantity = models.DecimalField(
        max_digits=18, decimal_places=4, validators=[MinValueValidator(0)]
    )
    unit_cost = models.DecimalField(
        max_digits=18, decimal_places=2, default=0, validators=[MinValueValidator(0)]
    )
    reference_type = models.CharField(max_length=50, blank=True)
    reference_id = models.UUIDField(null=True, blank=True)
    performed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True
    )
    note = models.TextField(blank=True)

    class Meta:
        indexes = [
            models.Index(fields=["organization", "variant", "created_at"]),
            models.Index(fields=["organization", "movement_type"]),
        ]

    def __str__(self):
        return f"{self.movement_type} {self.quantity} {self.variant.sku}"


class StockAdjustment(UUIDModel, TimeStampedModel):
    STATUS_PENDING = "pending"
    STATUS_COMPLETED = "completed"
    STATUS_REJECTED = "rejected"
    STATUS_CHOICES = [
        (STATUS_PENDING, "Pending"),
        (STATUS_COMPLETED, "Completed"),
        (STATUS_REJECTED, "Rejected"),
    ]

    organization = models.ForeignKey(
        "organizations.Organization", on_delete=models.CASCADE, related_name="adjustments"
    )
    variant = models.ForeignKey(
        "products.ProductVariant", on_delete=models.PROTECT, related_name="adjustments"
    )
    warehouse = models.ForeignKey(
        "warehouses.Warehouse", on_delete=models.PROTECT, related_name="adjustments"
    )
    location = models.ForeignKey(
        "warehouses.StorageLocation", on_delete=models.PROTECT, related_name="adjustments"
    )
    quantity_delta = models.DecimalField(max_digits=18, decimal_places=4)
    reason = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_PENDING)
    requested_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name="requested_adjustments",
    )
    approved_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="approved_adjustments",
    )
    approved_at = models.DateTimeField(null=True, blank=True)


class StockTransfer(UUIDModel, TimeStampedModel):
    STATUS_DRAFT = "draft"
    STATUS_COMPLETED = "completed"
    STATUS_CHOICES = [
        (STATUS_DRAFT, "Draft"),
        (STATUS_COMPLETED, "Completed"),
    ]

    organization = models.ForeignKey(
        "organizations.Organization", on_delete=models.CASCADE, related_name="transfers"
    )
    variant = models.ForeignKey(
        "products.ProductVariant", on_delete=models.PROTECT, related_name="transfers"
    )
    from_warehouse = models.ForeignKey(
        "warehouses.Warehouse", on_delete=models.PROTECT, related_name="outgoing_transfers"
    )
    from_location = models.ForeignKey(
        "warehouses.StorageLocation",
        on_delete=models.PROTECT,
        related_name="outgoing_transfers",
    )
    to_warehouse = models.ForeignKey(
        "warehouses.Warehouse", on_delete=models.PROTECT, related_name="incoming_transfers"
    )
    to_location = models.ForeignKey(
        "warehouses.StorageLocation",
        on_delete=models.PROTECT,
        related_name="incoming_transfers",
    )
    quantity = models.DecimalField(
        max_digits=18, decimal_places=4, validators=[MinValueValidator(0)]
    )
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_DRAFT)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True
    )
    completed_at = models.DateTimeField(null=True, blank=True)
