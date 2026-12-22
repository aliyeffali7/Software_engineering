"""Orders module services. Stock moves only through warehouse.services (ADR-001)."""

from decimal import Decimal

from django.db import transaction
from django.utils import timezone

from core.errors import RuleError
from warehouse import services as warehouse
from warehouse.models import Product

from . import rules
from .models import Order, OrderProduct, OrderService


def _lock(order_id):
    """Lock the order row so two edits of one order never interleave."""
    return Order.objects.select_for_update().get(pk=order_id)


def totals(order):
    return rules.order_totals(
        [s.price for s in order.services.all()],
        [(p.quantity, p.unit_price, p.cost_total) for p in order.products.all()],
        order.discount,
    )


def create_order(customer, mechanic=None, complaint=""):
    """US-5. Car data is copied from the customer, so old orders keep the car they had."""
    return Order.objects.create(
        customer=customer,
        mechanic=mechanic,
        car_brand=customer.car_brand,
        car_model=customer.car_model,
        plate=customer.plate,
        complaint=complaint,
    )


@transaction.atomic
def update_order(order_id, **fields):
    """Change the mechanic or complaint. R4 is checked under the row lock, and only the
    given columns are written, so a parallel "complete" is never overwritten."""
    order = _lock(order_id)
    rules.check_editable(order.status)
    for field, value in fields.items():
        setattr(order, field, value)
    order.save(update_fields=list(fields))
    return order


@transaction.atomic
def add_service(order_id, name, price):
    order = _lock(order_id)
    rules.check_editable(order.status)
    if price < 0:
        raise RuleError("R5", "Xidmət qiyməti mənfi ola bilməz.")
    return OrderService.objects.create(order=order, name=name, price=price)


@transaction.atomic
def remove_service(order_id, service_id):
    order = _lock(order_id)
    rules.check_editable(order.status)
    OrderService.objects.filter(order=order, pk=service_id).delete()


@transaction.atomic
def add_product(order_id, product_id, quantity, unit_price=None):
    """US-6. R4 (open only) + R1/R2 inside warehouse.take_stock (+ S9 row lock)."""
    order = _lock(order_id)
    rules.check_editable(order.status)
    product = Product.objects.get(pk=product_id)
    line = OrderProduct.objects.create(
        order=order,
        product=product,
        quantity=quantity,
        unit_price=product.sell_price if unit_price is None else unit_price,
    )
    line.cost_total = warehouse.take_stock(product.pk, quantity, order_product_id=line.pk)
    line.save(update_fields=["cost_total"])
    return line


@transaction.atomic
def remove_product(order_id, line_id):
    """US-7 / R3. Units go back to the batches they came from."""
    order = _lock(order_id)
    rules.check_editable(order.status)
    line = OrderProduct.objects.get(order=order, pk=line_id)
    warehouse.return_stock(line.product_id, line.pk, line.quantity)
    line.delete()


@transaction.atomic
def set_discount(order_id, discount):
    order = _lock(order_id)
    rules.check_editable(order.status)
    rules.check_discount(discount, totals(order).subtotal)
    order.discount = discount
    order.save(update_fields=["discount"])
    return order


@transaction.atomic
def complete(order_id):
    """US-8. R4 + R5. After this the order is locked and its profit counts."""
    order = _lock(order_id)
    t = totals(order)
    rules.check_can_complete(
        order.status, order.services.count(), order.products.count(), order.discount, t.subtotal
    )
    order.status = Order.Status.COMPLETED
    order.completed_at = timezone.now()
    order.save(update_fields=["status", "completed_at"])
    return order


@transaction.atomic
def reopen(order_id, user):
    """US-8 / R4. Stock does not move: the parts are still in the car."""
    order = _lock(order_id)
    paid = sum((p.amount for p in order.payments.all()), Decimal("0"))
    rules.check_can_reopen(order.status, user.is_admin, paid)
    order.status = Order.Status.OPEN
    order.completed_at = None
    order.save(update_fields=["status", "completed_at"])
    return order


@transaction.atomic
def cancel(order_id):
    """US-7 / R3 + R4. Every part returns to its batch, then the order is cancelled."""
    order = _lock(order_id)
    rules.check_can_cancel(order.status)
    for line in order.products.all():
        warehouse.return_stock(line.product_id, line.pk, line.quantity)
    order.status = Order.Status.CANCELLED
    order.save(update_fields=["status"])
    return order


def revenue_and_profit(since):
    """Completed orders since a moment: (revenue, profit)."""
    revenue = Decimal("0")
    profit = Decimal("0")
    qs = Order.objects.filter(status=Order.Status.COMPLETED, completed_at__gte=since)
    for order in qs.prefetch_related("services", "products"):
        t = totals(order)
        revenue += t.total
        profit += t.profit
    return revenue, profit
