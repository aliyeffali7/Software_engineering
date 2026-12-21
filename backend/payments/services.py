"""Payments module services. Reads orders, never changes them (ADR-005)."""

from decimal import Decimal

from django.db import transaction
from django.db.models import Sum
from django.db.models.functions import Coalesce

from orders.models import Order
from orders.services import totals

from . import rules
from .models import CustomerPayment

ZERO = Decimal("0")


def paid_amount(order):
    """Sum of payments; uses prefetched rows when they are there."""
    return sum((p.amount for p in order.payments.all()), ZERO)


def order_balance(order):
    """(total, paid, debt, status) of one order."""
    total = totals(order).total
    paid = paid_amount(order)
    return total, paid, rules.order_debt(total, paid), rules.payment_status(total, paid)


@transaction.atomic
def add_payment(order_id, amount, method=CustomerPayment.Method.CASH, note="", user=None):
    """US-11 / R9. The order row is locked, so two cashiers can't both pay the last debt."""
    order = Order.objects.select_for_update().get(pk=order_id)
    total = totals(order).total
    paid = CustomerPayment.objects.filter(order=order).aggregate(s=Coalesce(Sum("amount"), ZERO))[
        "s"
    ]
    rules.check_payment(order.status, amount, rules.order_debt(total, paid))
    return CustomerPayment.objects.create(
        order=order, amount=amount, method=method, note=note, created_by=user
    )


def debtor_orders():
    """US-12. Completed orders that are not fully paid, oldest first."""
    qs = (
        Order.objects.filter(status=Order.Status.COMPLETED)
        .select_related("customer", "mechanic")
        .prefetch_related("services", "products", "payments")
        .order_by("completed_at")
    )
    result = []
    for order in qs:
        total, paid, debt, status = order_balance(order)
        if debt > ZERO:
            result.append((order, total, paid, debt, status))
    return result


def total_customer_debt():
    return sum((row[3] for row in debtor_orders()), ZERO)


def collected_since(since):
    return CustomerPayment.objects.filter(created_at__gte=since).aggregate(
        s=Coalesce(Sum("amount"), ZERO)
    )["s"]
