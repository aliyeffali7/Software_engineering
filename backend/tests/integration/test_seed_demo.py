"""The demo seed must leave a consistent database: stock = batches = ledger."""

import pytest
from django.core.management import call_command
from django.db.models import Sum

from accounts.models import User
from orders.models import Order
from payments import services as payments
from warehouse.models import Product, ProductBatch, StockMovement

pytestmark = pytest.mark.django_db


def test_seed_demo_builds_consistent_history():
    call_command("seed_demo")

    assert User.objects.filter(email="admin@servo.az", role=User.Role.ADMIN).exists()
    assert Order.objects.filter(status=Order.Status.COMPLETED).count() > 100
    assert Order.objects.filter(status=Order.Status.OPEN).exists()
    assert Order.objects.filter(status=Order.Status.CANCELLED).exists()

    for product in Product.objects.all():
        in_batches = ProductBatch.objects.filter(product=product).aggregate(
            s=Sum("remaining_quantity")
        )["s"]
        in_ledger = StockMovement.objects.filter(product=product).aggregate(s=Sum("quantity"))["s"]
        assert product.stock_quantity == (in_batches or 0) == (in_ledger or 0), product.code

    # R9: nobody paid more than the order total, and some debts are left to show.
    for order in Order.objects.filter(status=Order.Status.COMPLETED).prefetch_related(
        "services", "products", "payments"
    ):
        total, paid, _, _ = payments.order_balance(order)
        assert paid <= total, order.pk
    assert len(payments.debtor_orders()) >= 3

    # Records the defense guide relies on.
    assert Product.objects.get(code="BP-200").stock_quantity == 4
    assert list(
        ProductBatch.objects.filter(product__code="OF-100")
        .order_by("received_at", "id")
        .values_list("remaining_quantity", flat=True)
    ) == [4, 5]
    murad_done = Order.objects.get(
        customer__full_name="Murad Həsənov", status=Order.Status.COMPLETED
    )
    murad_done = Order.objects.prefetch_related("services", "products", "payments").get(
        pk=murad_done.pk
    )
    assert payments.order_balance(murad_done)[1:3] == (50, 63)

    # Running it again on a filled database changes nothing.
    count = Order.objects.count()
    call_command("seed_demo")
    assert Order.objects.count() == count
