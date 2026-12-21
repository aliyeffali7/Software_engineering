"""Order business rules as pure functions (no database). Tested in tests/unit/."""

from dataclasses import dataclass
from decimal import Decimal

from core.errors import RuleError

ZERO = Decimal("0")

OPEN = "OPEN"
COMPLETED = "COMPLETED"
CANCELLED = "CANCELLED"


@dataclass(frozen=True)
class Totals:
    services: Decimal
    products: Decimal
    subtotal: Decimal
    discount: Decimal
    total: Decimal
    cost: Decimal
    profit: Decimal


def order_totals(service_prices, product_lines, discount=ZERO):
    """`product_lines` = iterable of (quantity, unit_price, cost_total).

    profit = what the customer pays − FIFO cost of the parts (R2).
    """
    services = sum(service_prices, ZERO)
    products = ZERO
    cost = ZERO
    for quantity, unit_price, cost_total in product_lines:
        products += unit_price * quantity
        cost += cost_total
    subtotal = services + products
    total = subtotal - discount
    return Totals(services, products, subtotal, discount, total, cost, total - cost)


def check_editable(status):
    """R4. Only an open order can change. Completed and cancelled orders are locked."""
    if status == COMPLETED:
        raise RuleError(
            "R4", "Tamamlanmış sifarişi dəyişmək olmaz. Əvvəlcə yenidən açın.", http_status=409
        )
    if status == CANCELLED:
        raise RuleError("R4", "Ləğv edilmiş sifarişi dəyişmək olmaz.", http_status=409)


def check_discount(discount, subtotal):
    """R5. Discount is between 0 and the order's subtotal."""
    if discount < 0:
        raise RuleError("R5", "Endirim mənfi ola bilməz.")
    if discount > subtotal:
        raise RuleError(
            "R5", f"Endirim ({discount} AZN) sifariş məbləğindən ({subtotal} AZN) çox ola bilməz."
        )


def check_can_complete(status, service_count, product_count, discount, subtotal):
    """R4 + R5. Complete only an open order that has at least one line."""
    check_editable(status)
    if service_count + product_count == 0:
        raise RuleError(
            "R5", "Boş sifarişi tamamlamaq olmaz: ən azı bir xidmət və ya hissə lazımdır."
        )
    check_discount(discount, subtotal)


def check_can_reopen(status, is_admin, paid=ZERO):
    """R4. Only the admin can reopen, and only a completed order.

    R9. An order the customer has already paid for (even in part) stays closed,
    otherwise its total could drop below what was paid.
    """
    if not is_admin:
        raise RuleError("R4", "Sifarişi yalnız rəhbər yenidən aça bilər.", http_status=403)
    if status != COMPLETED:
        raise RuleError("R4", "Yalnız tamamlanmış sifariş yenidən açıla bilər.", http_status=409)
    if paid > ZERO:
        raise RuleError("R9", "Ödənişi olan sifarişi yenidən açmaq olmaz.", http_status=409)


def check_can_cancel(status):
    """R3 + R4. Only an open order can be cancelled; its parts go back to stock."""
    if status != OPEN:
        raise RuleError("R4", "Yalnız açıq sifariş ləğv edilə bilər.", http_status=409)


def can_view_order(is_admin, user_id, mechanic_id):
    """R8. Admin sees every order, a mechanic only orders assigned to them."""
    return is_admin or (mechanic_id is not None and user_id == mechanic_id)


# R8: fields a mechanic never receives from the API.
HIDDEN_FROM_MECHANIC = ("cost_total", "cost", "profit")


def hide_costs(data):
    """R8. Remove purchase-cost fields (recursively) from an order's JSON."""
    if isinstance(data, dict):
        return {k: hide_costs(v) for k, v in data.items() if k not in HIDDEN_FROM_MECHANIC}
    if isinstance(data, list):
        return [hide_costs(v) for v in data]
    return data
