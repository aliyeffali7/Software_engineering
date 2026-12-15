from decimal import Decimal

from django.conf import settings
from django.db import models


class Order(models.Model):
    """A repair job for one car (iş sifarişi)."""

    class Status(models.TextChoices):
        OPEN = "OPEN", "Açıq"
        COMPLETED = "COMPLETED", "Tamamlanıb"
        CANCELLED = "CANCELLED", "Ləğv edilib"

    customer = models.ForeignKey(
        "customers.Customer", on_delete=models.PROTECT, related_name="orders"
    )
    mechanic = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="assigned_orders",
    )
    car_brand = models.CharField(max_length=60, blank=True, default="")
    car_model = models.CharField(max_length=60, blank=True, default="")
    plate = models.CharField(max_length=20, blank=True, default="")
    complaint = models.CharField(max_length=500, blank=True, default="")
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.OPEN)
    discount = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0"))
    created_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"Sifariş #{self.pk}"


class OrderService(models.Model):
    """Labour line (e.g. 'Yağ dəyişmə')."""

    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="services")
    name = models.CharField(max_length=200)
    price = models.DecimalField(max_digits=12, decimal_places=2)


class OrderProduct(models.Model):
    """Part line. `cost_total` is the FIFO purchase cost of these units (R2)."""

    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="products")
    product = models.ForeignKey("warehouse.Product", on_delete=models.PROTECT)
    quantity = models.PositiveIntegerField()
    unit_price = models.DecimalField(max_digits=12, decimal_places=2)
    cost_total = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0"))

    @property
    def line_total(self):
        return self.unit_price * self.quantity
