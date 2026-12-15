"""Unit tests for order rules. No database."""

from decimal import Decimal as D

import pytest

from core.errors import RuleError
from orders.rules import (
    CANCELLED,
    COMPLETED,
    OPEN,
    can_view_order,
    check_can_cancel,
    check_can_complete,
    check_can_reopen,
    check_discount,
    check_editable,
    hide_costs,
    order_totals,
)


def test_totals_and_profit_use_fifo_cost():
    """Service 20 + 1 oil (75, cost 50) + 1 filter (18, cost 10) - discount 3."""
    t = order_totals([D("20")], [(1, D("75"), D("50")), (1, D("18"), D("10"))], D("3"))
    assert t.subtotal == D("113")
    assert t.total == D("110")
    assert t.cost == D("60")
    assert t.profit == D("50")


def test_empty_order_totals_are_zero():
    t = order_totals([], [])
    assert t.total == D("0") and t.profit == D("0")


# ---------------------------------------------------------------- R4: lock


def test_open_order_is_editable():
    check_editable(OPEN)


def test_s4_completed_order_is_locked():
    """S4 (R4): a completed order cannot be changed."""
    with pytest.raises(RuleError) as err:
        check_editable(COMPLETED)
    assert err.value.rule == "R4"
    assert err.value.http_status == 409


def test_r4_cancelled_order_is_locked():
    with pytest.raises(RuleError):
        check_editable(CANCELLED)


def test_s5_mechanic_cannot_reopen():
    """S5 (R4): only the admin reopens a completed order."""
    with pytest.raises(RuleError) as err:
        check_can_reopen(COMPLETED, is_admin=False)
    assert err.value.rule == "R4"
    assert err.value.http_status == 403


def test_r4_admin_reopens_completed_order():
    check_can_reopen(COMPLETED, is_admin=True)


def test_r4_only_completed_order_can_be_reopened():
    with pytest.raises(RuleError):
        check_can_reopen(OPEN, is_admin=True)


def test_r4_only_open_order_can_be_cancelled():
    check_can_cancel(OPEN)
    with pytest.raises(RuleError):
        check_can_cancel(COMPLETED)


# ---------------------------------------------------------------- R5: discount / complete


def test_s6_discount_above_subtotal_is_refused():
    """S6 (R5): order of 100 AZN, discount 120 AZN -> refused."""
    with pytest.raises(RuleError) as err:
        check_discount(D("120"), D("100"))
    assert err.value.rule == "R5"


def test_r5_discount_equal_to_subtotal_is_allowed():
    check_discount(D("100"), D("100"))


def test_r5_negative_discount_is_refused():
    with pytest.raises(RuleError):
        check_discount(D("-1"), D("100"))


def test_s7_empty_order_cannot_be_completed():
    """S7 (R5): no service and no part -> cannot complete."""
    with pytest.raises(RuleError) as err:
        check_can_complete(OPEN, 0, 0, D("0"), D("0"))
    assert err.value.rule == "R5"


def test_r5_order_with_one_line_can_be_completed():
    check_can_complete(OPEN, 1, 0, D("0"), D("20"))


def test_r4_completed_order_cannot_be_completed_again():
    with pytest.raises(RuleError) as err:
        check_can_complete(COMPLETED, 1, 0, D("0"), D("20"))
    assert err.value.rule == "R4"


# ---------------------------------------------------------------- R8: mechanic view


def test_r8_admin_sees_every_order():
    assert can_view_order(True, 1, 2)
    assert can_view_order(True, 1, None)


def test_r8_mechanic_sees_only_own_order():
    assert can_view_order(False, 5, 5)
    assert not can_view_order(False, 5, 6)
    assert not can_view_order(False, 5, None)


def test_r8_cost_fields_are_removed_recursively():
    data = {
        "id": 1,
        "totals": {"total": "10", "cost": "6", "profit": "4"},
        "products": [{"id": 3, "unit_price": "10", "cost_total": "6"}],
    }
    clean = hide_costs(data)
    assert clean == {
        "id": 1,
        "totals": {"total": "10"},
        "products": [{"id": 3, "unit_price": "10"}],
    }
