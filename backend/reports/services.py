"""Reads completed orders and payments and turns them into report rows (R10)."""

from datetime import datetime, time

from django.db.models import Sum
from django.db.models.functions import TruncMonth
from django.utils import timezone

from orders.models import Order
from orders.services import totals
from payments.models import CustomerPayment

from . import rules


def period_start(keys):
    year, month = keys[0]
    naive = datetime.combine(datetime(year, month, 1).date(), time.min)
    return timezone.make_aware(naive, timezone.get_current_timezone())


def completed_rows(since):
    """R10. Only completed orders, grouped later by their local completion month."""
    qs = (
        Order.objects.filter(status=Order.Status.COMPLETED, completed_at__gte=since)
        .select_related("mechanic")
        .prefetch_related("services", "products__product")
    )
    rows = []
    for order in qs:
        t = totals(order)
        local = timezone.localtime(order.completed_at)
        rows.append(
            rules.OrderRow(
                month=(local.year, local.month),
                total=t.total,
                cost=t.cost,
                services=t.services,
                mechanic=str(order.mechanic) if order.mechanic else None,
                lines=tuple(
                    (p.product.code, p.product.name, p.quantity, p.line_total, p.cost_total)
                    for p in order.products.all()
                ),
            )
        )
    return rows


def collected_by_month(since):
    qs = (
        CustomerPayment.objects.filter(created_at__gte=since)
        .annotate(m=TruncMonth("created_at"))
        .values("m")
        .annotate(s=Sum("amount"))
    )
    result = {}
    for row in qs:
        local = timezone.localtime(row["m"]) if timezone.is_aware(row["m"]) else row["m"]
        result[(local.year, local.month)] = row["s"]
    return result


def build(months):
    keys = rules.month_keys(timezone.localdate(), rules.check_months(months))
    since = period_start(keys)
    return keys, since, completed_rows(since)
