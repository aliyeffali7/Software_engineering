"""Warehouse business rules as pure functions (no database).

Because they take plain values and return plain values, every rule here is
tested by `tests/unit/` without PostgreSQL. `services.py` loads data from the
database, calls these functions, and writes the result back.
"""

from dataclasses import dataclass
from decimal import Decimal

from core.errors import RuleError

ZERO = Decimal("0")


@dataclass(frozen=True)
class BatchStock:
    batch_id: int
    remaining: int
    unit_cost: Decimal


@dataclass(frozen=True)
class Take:
    batch_id: int
    quantity: int
    unit_cost: Decimal

    @property
    def cost(self):
        return self.unit_cost * self.quantity


def check_quantity(quantity):
    if not isinstance(quantity, int) or quantity <= 0:
        raise RuleError("R1", "Say müsbət tam ədəd olmalıdır.")


def plan_fifo(batches, quantity, product_name="Məhsul"):
    """R1 + R2. Decide how many units to take from each batch, oldest first.

    `batches` must already be sorted oldest first. Raises R1 if total stock is
    not enough: we never take part of an order line.
    """
    check_quantity(quantity)
    available = sum(b.remaining for b in batches)
    if available < quantity:
        raise RuleError(
            "R1",
            f"'{product_name}' üçün anbarda kifayət qədər qalıq yoxdur. "
            f"İstənilən: {quantity}, mövcud: {available}.",
        )
    plan = []
    left = quantity
    for batch in batches:
        if left == 0:
            break
        take = min(batch.remaining, left)
        if take > 0:
            plan.append(Take(batch.batch_id, take, batch.unit_cost))
            left -= take
    return plan


def plan_cost(plan):
    return sum((t.cost for t in plan), ZERO)


def plan_return(taken, quantity):
    """R3. Put `quantity` units back into the batches they were taken from.

    `taken` is a list of BatchStock where `remaining` means "units of this order
    line still out of this batch". Newest batch gets units back first, so the
    oldest batch stays the next one to be used (FIFO stays correct).
    """
    check_quantity(quantity)
    out_total = sum(t.remaining for t in taken)
    if quantity > out_total:
        raise RuleError(
            "R3", f"Qaytarılan say ({quantity}) götürülən saydan ({out_total}) çox ola bilməz."
        )
    plan = []
    left = quantity
    for batch in sorted(taken, key=lambda t: t.batch_id, reverse=True):
        if left == 0:
            break
        back = min(batch.remaining, left)
        if back > 0:
            plan.append(Take(batch.batch_id, back, batch.unit_cost))
            left -= back
    return plan


def purchase_total(lines):
    """`lines` = iterable of (quantity, unit_cost)."""
    total = ZERO
    for quantity, unit_cost in lines:
        check_quantity(quantity)
        if unit_cost < 0:
            raise RuleError("R6", "Alış qiyməti mənfi ola bilməz.")
        total += unit_cost * quantity
    return total


def check_initial_payment(total, paid):
    """R6. On a purchase you can pay 0 (fully on credit) up to the full total."""
    if paid < 0:
        raise RuleError("R6", "Ödəniş mənfi ola bilməz.")
    if paid > total:
        raise RuleError(
            "R6", f"Ödəniş ({paid} AZN) qaimə məbləğindən ({total} AZN) çox ola bilməz."
        )


def supplier_debt(total, paid):
    """R6. Unpaid part of a purchase is the debt to the supplier."""
    return total - paid


def check_debt_payment(debt, amount):
    """R6. A payment must be positive and not more than what is still owed."""
    if amount <= 0:
        raise RuleError("R6", "Ödəniş məbləği müsbət olmalıdır.")
    if amount > debt:
        raise RuleError("R6", f"Ödəniş ({amount} AZN) qalan borcdan ({debt} AZN) çox ola bilməz.")


def check_can_cancel_purchase(is_active, batches):
    """R7. A purchase can be cancelled only if none of its units were used.

    `batches` = iterable of (quantity, remaining_quantity) for each line.
    """
    if not is_active:
        raise RuleError("R7", "Bu alış artıq ləğv edilib.")
    for quantity, remaining in batches:
        if remaining != quantity:
            raise RuleError(
                "R7",
                "Bu alışın məhsullarından artıq istifadə olunub, ona görə ləğv etmək olmaz.",
                http_status=409,
            )


def is_low_stock(stock_quantity, threshold):
    return stock_quantity <= threshold
