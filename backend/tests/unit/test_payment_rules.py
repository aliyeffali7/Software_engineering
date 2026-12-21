"""R9 customer payment rules, without a database."""

from decimal import Decimal as D

import pytest

from core.errors import RuleError
from orders import rules as order_rules
from payments import rules


def test_debt_is_total_minus_paid():
    assert rules.order_debt(D("100"), D("60")) == D("40")


def test_debt_never_goes_below_zero():
    assert rules.order_debt(D("100"), D("120")) == D("0")


@pytest.mark.parametrize(
    ("total", "paid", "status"),
    [
        (D("100"), D("0"), rules.UNPAID),
        (D("100"), D("60"), rules.PARTIAL),
        (D("100"), D("100"), rules.PAID),
        (D("0"), D("0"), rules.PAID),
    ],
)
def test_order_counts_as_paid_only_without_debt(total, paid, status):
    assert rules.payment_status(total, paid) == status


def test_payment_up_to_debt_is_accepted():
    rules.check_payment("COMPLETED", D("40"), D("40"))


def test_s12_payment_above_debt_is_refused():
    with pytest.raises(RuleError) as err:
        rules.check_payment("COMPLETED", D("50"), D("40"))
    assert err.value.rule == "R9"


@pytest.mark.parametrize("amount", [D("0"), D("-5")])
def test_payment_must_be_positive(amount):
    with pytest.raises(RuleError) as err:
        rules.check_payment("COMPLETED", amount, D("40"))
    assert err.value.rule == "R9"


@pytest.mark.parametrize("status", ["OPEN", "CANCELLED"])
def test_s13_only_completed_order_takes_payment(status):
    with pytest.raises(RuleError) as err:
        rules.check_payment(status, D("10"), D("40"))
    assert err.value.rule == "R9"
    assert err.value.http_status == 409


def test_s14_paid_order_cannot_be_reopened():
    with pytest.raises(RuleError) as err:
        order_rules.check_can_reopen("COMPLETED", True, paid=D("10"))
    assert err.value.rule == "R9"


def test_unpaid_order_can_still_be_reopened():
    order_rules.check_can_reopen("COMPLETED", True, paid=D("0"))
