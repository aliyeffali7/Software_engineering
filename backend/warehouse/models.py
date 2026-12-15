from decimal import Decimal

from django.conf import settings
from django.db import models
from django.db.models import F, Q


class Supplier(models.Model):
    name = models.CharField(max_length=150, unique=True)
    phone = models.CharField(max_length=30, blank=True, default="")

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class Product(models.Model):
    """A spare part. `stock_quantity` is always the sum of its batches' `remaining_quantity`."""

    name = models.CharField(max_length=200)
    code = models.CharField(max_length=60, unique=True)
    unit = models.CharField(max_length=20, default="ədəd")
    sell_price = models.DecimalField(max_digits=12, decimal_places=2)
    stock_quantity = models.PositiveIntegerField(default=0)
    low_stock_threshold = models.PositiveIntegerField(default=2)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return f"{self.name} [{self.code}]"


class Purchase(models.Model):
    """A supplier invoice (qaimə). Unpaid part is a debt to the supplier (R6)."""

    class Status(models.TextChoices):
        ACTIVE = "ACTIVE", "Aktiv"
        CANCELLED = "CANCELLED", "Ləğv edilib"

    supplier = models.ForeignKey(Supplier, on_delete=models.PROTECT, related_name="purchases")
    invoice_no = models.CharField(max_length=60, blank=True, default="")
    total = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0"))
    paid_amount = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0"))
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.ACTIVE)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        constraints = [
            models.CheckConstraint(
                condition=Q(paid_amount__gte=0) & Q(paid_amount__lte=F("total")),
                name="purchase_paid_between_0_and_total",
            )
        ]

    @property
    def debt(self):
        return self.total - self.paid_amount


class PurchaseLine(models.Model):
    purchase = models.ForeignKey(Purchase, on_delete=models.CASCADE, related_name="lines")
    product = models.ForeignKey(Product, on_delete=models.PROTECT, related_name="purchase_lines")
    quantity = models.PositiveIntegerField()
    unit_cost = models.DecimalField(max_digits=12, decimal_places=2)

    @property
    def line_total(self):
        return self.unit_cost * self.quantity


class ProductBatch(models.Model):
    """One delivery of a product at one cost. Stock leaves batches oldest first (R2)."""

    product = models.ForeignKey(Product, on_delete=models.PROTECT, related_name="batches")
    purchase_line = models.OneToOneField(
        PurchaseLine, on_delete=models.PROTECT, related_name="batch", null=True, blank=True
    )
    unit_cost = models.DecimalField(max_digits=12, decimal_places=2)
    quantity = models.PositiveIntegerField()
    remaining_quantity = models.PositiveIntegerField()
    received_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["received_at", "id"]
        constraints = [
            # The database itself refuses negative stock, even if code has a bug (S9).
            models.CheckConstraint(
                condition=Q(remaining_quantity__lte=F("quantity")),
                name="batch_remaining_not_above_quantity",
            )
        ]


class StockMovement(models.Model):
    """Ledger: every stock change is one row per batch. Never edited, never deleted.

    `order_product_id` is a plain number, not a foreign key: the warehouse module
    does not know the orders module's tables (ADR-001). It lets us put returned
    parts back into exactly the batches they came from (R3).
    """

    class Kind(models.TextChoices):
        PURCHASE_IN = "PURCHASE_IN", "Alış"
        PURCHASE_CANCEL = "PURCHASE_CANCEL", "Alışın ləğvi"
        ORDER_OUT = "ORDER_OUT", "Sifarişə çıxış"
        ORDER_RETURN = "ORDER_RETURN", "Sifarişdən qaytarma"
        WRITE_OFF = "WRITE_OFF", "Silinmə"

    product = models.ForeignKey(Product, on_delete=models.PROTECT, related_name="movements")
    batch = models.ForeignKey(ProductBatch, on_delete=models.PROTECT, related_name="movements")
    kind = models.CharField(max_length=20, choices=Kind.choices)
    quantity = models.IntegerField(help_text="Müsbət: anbara giriş, mənfi: çıxış")
    unit_cost = models.DecimalField(max_digits=12, decimal_places=2)
    order_product_id = models.PositiveBigIntegerField(null=True, blank=True, db_index=True)
    note = models.CharField(max_length=300, blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]


class SupplierPayment(models.Model):
    purchase = models.ForeignKey(Purchase, on_delete=models.PROTECT, related_name="payments")
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
