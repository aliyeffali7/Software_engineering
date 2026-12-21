from django.conf import settings
from django.db import models


class CustomerPayment(models.Model):
    """Money the customer paid for a completed order. An order can be paid in parts (R9)."""

    class Method(models.TextChoices):
        CASH = "CASH", "Nağd"
        CARD = "CARD", "Kart"
        TRANSFER = "TRANSFER", "Köçürmə"

    order = models.ForeignKey("orders.Order", on_delete=models.PROTECT, related_name="payments")
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    method = models.CharField(max_length=10, choices=Method.choices, default=Method.CASH)
    note = models.CharField(max_length=200, blank=True, default="")
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(amount__gt=0), name="customer_payment_amount_positive"
            )
        ]

    def __str__(self):
        return f"{self.amount} AZN → sifariş #{self.order_id}"
