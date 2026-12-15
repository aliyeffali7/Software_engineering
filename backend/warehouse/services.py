"""Warehouse module public interface.

Every stock change goes through a function here. Each one runs in one database
transaction and keeps three things in step: `Product.stock_quantity`,
`ProductBatch.remaining_quantity` and the `StockMovement` ledger.

Other modules (orders) call only `take_stock` and `return_stock`.
"""

from decimal import Decimal

from django.db import transaction
from django.db.models import F, Sum

from core.errors import RuleError

from . import rules
from .models import (
    Product,
    ProductBatch,
    Purchase,
    PurchaseLine,
    StockMovement,
    Supplier,
    SupplierPayment,
)

Kind = StockMovement.Kind


def _lock_product(product_id):
    """Lock the product row until the transaction ends.

    This is what makes S9 safe: if two requests want the last unit at the same
    moment, the second one waits here, then sees stock_quantity = 0 and gets R1.
    """
    try:
        return Product.objects.select_for_update().get(pk=product_id)
    except Product.DoesNotExist as exc:
        raise RuleError("R1", "Məhsul tapılmadı.", http_status=404) from exc


def _apply(product, plan, kind, sign, order_product_id=None, note=""):
    """Write a plan (list of rules.Take) to batches, ledger and product stock."""
    for take in plan:
        ProductBatch.objects.filter(pk=take.batch_id).update(
            remaining_quantity=F("remaining_quantity") + sign * take.quantity
        )
        StockMovement.objects.create(
            product=product,
            batch_id=take.batch_id,
            kind=kind,
            quantity=sign * take.quantity,
            unit_cost=take.unit_cost,
            order_product_id=order_product_id,
            note=note,
        )
    moved = sum(t.quantity for t in plan)
    Product.objects.filter(pk=product.pk).update(stock_quantity=F("stock_quantity") + sign * moved)
    return rules.plan_cost(plan)


@transaction.atomic
def create_purchase(supplier: Supplier, lines, paid_amount=Decimal("0"), user=None, invoice_no=""):
    """US-2. `lines` = list of (product, quantity, unit_cost). Each line becomes one batch."""
    if not lines:
        raise RuleError("R6", "Qaimədə ən azı bir sətir olmalıdır.")
    total = rules.purchase_total((q, c) for _, q, c in lines)
    rules.check_initial_payment(total, paid_amount)

    purchase = Purchase.objects.create(
        supplier=supplier,
        invoice_no=invoice_no,
        total=total,
        paid_amount=paid_amount,
        created_by=user,
    )
    if paid_amount > 0:
        SupplierPayment.objects.create(purchase=purchase, amount=paid_amount)

    for product, quantity, unit_cost in lines:
        product = _lock_product(product.pk)
        line = PurchaseLine.objects.create(
            purchase=purchase, product=product, quantity=quantity, unit_cost=unit_cost
        )
        batch = ProductBatch.objects.create(
            product=product,
            purchase_line=line,
            unit_cost=unit_cost,
            quantity=quantity,
            remaining_quantity=0,
        )
        plan = [rules.Take(batch.pk, quantity, unit_cost)]
        _apply(product, plan, Kind.PURCHASE_IN, +1, note=f"Qaimə #{purchase.pk}")
    return purchase


@transaction.atomic
def pay_supplier(purchase_id, amount):
    """US-3 / R6. Pay part or all of a purchase's debt."""
    purchase = Purchase.objects.select_for_update().get(pk=purchase_id)
    if purchase.status != Purchase.Status.ACTIVE:
        raise RuleError("R6", "Ləğv edilmiş alışa ödəniş edilə bilməz.")
    rules.check_debt_payment(rules.supplier_debt(purchase.total, purchase.paid_amount), amount)
    purchase.paid_amount += amount
    purchase.save(update_fields=["paid_amount"])
    SupplierPayment.objects.create(purchase=purchase, amount=amount)
    return purchase


@transaction.atomic
def cancel_purchase(purchase_id):
    """R7. Undo a purchase whose units are all still on the shelf."""
    purchase = Purchase.objects.select_for_update().get(pk=purchase_id)
    lines = list(purchase.lines.select_related("product"))
    for line in lines:
        _lock_product(line.product_id)
    batches = {
        b.purchase_line_id: b
        for b in ProductBatch.objects.select_for_update().filter(purchase_line__in=lines)
    }
    rules.check_can_cancel_purchase(
        purchase.status == Purchase.Status.ACTIVE,
        [(b.quantity, b.remaining_quantity) for b in batches.values()],
    )
    for line in lines:
        batch = batches[line.pk]
        plan = [rules.Take(batch.pk, batch.remaining_quantity, batch.unit_cost)]
        _apply(line.product, plan, Kind.PURCHASE_CANCEL, -1, note=f"Qaimə #{purchase.pk} ləğvi")
    purchase.status = Purchase.Status.CANCELLED
    purchase.save(update_fields=["status"])
    return purchase


@transaction.atomic
def take_stock(product_id, quantity, order_product_id=None, kind=Kind.ORDER_OUT, note=""):
    """R1 + R2 (+ S9). Take units out of stock, oldest batch first. Returns their total cost."""
    product = _lock_product(product_id)
    batches = list(
        ProductBatch.objects.select_for_update()
        .filter(product=product, remaining_quantity__gt=0)
        .order_by("received_at", "id")
    )
    plan = rules.plan_fifo(
        [rules.BatchStock(b.pk, b.remaining_quantity, b.unit_cost) for b in batches],
        quantity,
        product.name,
    )
    return _apply(product, plan, kind, -1, order_product_id=order_product_id, note=note)


@transaction.atomic
def return_stock(product_id, order_product_id, quantity):
    """R3. Put an order line's units back into the same batches. Returns their total cost."""
    product = _lock_product(product_id)
    per_batch = (
        StockMovement.objects.filter(order_product_id=order_product_id)
        .values("batch_id", "unit_cost")
        .annotate(net=Sum("quantity"))
    )
    taken = [
        rules.BatchStock(row["batch_id"], -row["net"], row["unit_cost"])
        for row in per_batch
        if row["net"] < 0
    ]
    plan = rules.plan_return(taken, quantity)
    return _apply(product, plan, Kind.ORDER_RETURN, +1, order_product_id=order_product_id)


def write_off(product_id, quantity, note=""):
    """Broken or lost parts leave stock the same FIFO way, with no order."""
    return take_stock(product_id, quantity, kind=Kind.WRITE_OFF, note=note)


def stock_value():
    """Money in the warehouse right now: sum of remaining units at their batch cost."""
    total = Decimal("0")
    for b in ProductBatch.objects.filter(remaining_quantity__gt=0).only(
        "remaining_quantity", "unit_cost"
    ):
        total += b.remaining_quantity * b.unit_cost
    return total


def total_supplier_debt():
    agg = Purchase.objects.filter(status=Purchase.Status.ACTIVE).aggregate(
        total=Sum("total"), paid=Sum("paid_amount")
    )
    return (agg["total"] or Decimal("0")) - (agg["paid"] or Decimal("0"))


def low_stock_products():
    return [
        p
        for p in Product.objects.all()
        if rules.is_low_stock(p.stock_quantity, p.low_stock_threshold)
    ]
