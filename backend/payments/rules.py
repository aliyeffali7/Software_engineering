"""Customer payment rules (R9) as pure functions. Tested in tests/unit/test_payment_rules.py."""

from decimal import Decimal

from core.errors import RuleError

ZERO = Decimal("0")

UNPAID = "UNPAID"
PARTIAL = "PARTIAL"
PAID = "PAID"

STATUS_LABELS = {UNPAID: "Ödənilməyib", PARTIAL: "Qismən ödənilib", PAID: "Ödənilib"}


def order_debt(total, paid):
    """R9. What the customer still owes for one order."""
    return max(total - paid, ZERO)


def payment_status(total, paid):
    """R9. An order counts as paid only when nothing is owed."""
    if paid >= total:
        return PAID
    if paid > ZERO:
        return PARTIAL
    return UNPAID


def check_payment(order_status, amount, debt):
    """R9. Payments go to completed orders only, are positive and never above the debt."""
    if order_status != "COMPLETED":
        raise RuleError("R9", "Ödəniş yalnız tamamlanmış sifarişə qəbul edilir.", http_status=409)
    if amount <= ZERO:
        raise RuleError("R9", "Ödəniş məbləği 0-dan böyük olmalıdır.")
    if amount > debt:
        raise RuleError(
            "R9", f"Ödəniş ({amount} AZN) sifarişin borcundan ({debt} AZN) çox ola bilməz."
        )
