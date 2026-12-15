"""Unit tests for warehouse rules. No database: run with `pytest tests/unit`."""

from decimal import Decimal as D

import pytest

from core.errors import RuleError
from warehouse.rules import (
    BatchStock,
    check_can_cancel_purchase,
    check_debt_payment,
    check_initial_payment,
    is_low_stock,
    plan_cost,
    plan_fifo,
    plan_return,
    purchase_total,
    supplier_debt,
)

# Oldest first: 2 units at 10 AZN, then 3 units at 12 AZN.
BATCHES = [BatchStock(1, 2, D("10")), BatchStock(2, 3, D("12"))]


# ---------------------------------------------------------------- R1: stock limit


def test_s1_more_than_stock_is_refused():
    """S1 (R1): 5 units in stock, 6 requested -> refused with rule R1."""
    with pytest.raises(RuleError) as err:
        plan_fifo(BATCHES, 6, "Yağ filtri")
    assert err.value.rule == "R1"
    assert "mövcud: 5" in err.value.message


def test_r1_exactly_all_stock_is_allowed():
    plan = plan_fifo(BATCHES, 5)
    assert sum(t.quantity for t in plan) == 5


def test_r1_empty_warehouse_is_refused():
    with pytest.raises(RuleError) as err:
        plan_fifo([], 1)
    assert err.value.rule == "R1"


@pytest.mark.parametrize("bad", [0, -1])
def test_r1_quantity_must_be_positive(bad):
    with pytest.raises(RuleError):
        plan_fifo(BATCHES, bad)


# ---------------------------------------------------------------- R2: FIFO cost


def test_s2_oldest_batch_is_used_first_and_cost_is_fifo():
    """S2 (R2): take 3 -> 2 from batch 1 (10 AZN) + 1 from batch 2 (12 AZN) = 32 AZN."""
    plan = plan_fifo(BATCHES, 3)
    assert [(t.batch_id, t.quantity) for t in plan] == [(1, 2), (2, 1)]
    assert plan_cost(plan) == D("32")


def test_r2_small_take_stays_in_oldest_batch():
    plan = plan_fifo(BATCHES, 1)
    assert [(t.batch_id, t.quantity) for t in plan] == [(1, 1)]
    assert plan_cost(plan) == D("10")


def test_r2_empty_batches_are_skipped():
    batches = [BatchStock(1, 0, D("10")), BatchStock(2, 3, D("12"))]
    plan = plan_fifo(batches, 2)
    assert [(t.batch_id, t.quantity) for t in plan] == [(2, 2)]


# ---------------------------------------------------------------- R3: returns


def test_r3_return_goes_to_newest_batch_first():
    """Line took 2 from batch 1 and 1 from batch 2. Returning 1 refills batch 2 first."""
    taken = [BatchStock(1, 2, D("10")), BatchStock(2, 1, D("12"))]
    plan = plan_return(taken, 1)
    assert [(t.batch_id, t.quantity) for t in plan] == [(2, 1)]
    assert plan_cost(plan) == D("12")


def test_r3_full_return_restores_every_batch():
    taken = [BatchStock(1, 2, D("10")), BatchStock(2, 1, D("12"))]
    plan = plan_return(taken, 3)
    assert sorted((t.batch_id, t.quantity) for t in plan) == [(1, 2), (2, 1)]
    assert plan_cost(plan) == D("32")


def test_r3_cannot_return_more_than_taken():
    with pytest.raises(RuleError) as err:
        plan_return([BatchStock(1, 2, D("10"))], 3)
    assert err.value.rule == "R3"


# ---------------------------------------------------------------- R6: supplier debt


def test_s8_credit_purchase_creates_debt():
    """S8 (R6): invoice 100 AZN, paid 30 AZN -> debt 70 AZN."""
    total = purchase_total([(5, D("10")), (2, D("25"))])
    assert total == D("100")
    check_initial_payment(total, D("30"))
    assert supplier_debt(total, D("30")) == D("70")


def test_r6_payment_above_invoice_is_refused():
    with pytest.raises(RuleError) as err:
        check_initial_payment(D("100"), D("101"))
    assert err.value.rule == "R6"


def test_r6_payment_above_remaining_debt_is_refused():
    with pytest.raises(RuleError) as err:
        check_debt_payment(D("70"), D("70.01"))
    assert err.value.rule == "R6"


def test_r6_full_debt_payment_is_allowed():
    check_debt_payment(D("70"), D("70"))


@pytest.mark.parametrize("bad", [D("0"), D("-5")])
def test_r6_payment_must_be_positive(bad):
    with pytest.raises(RuleError):
        check_debt_payment(D("70"), bad)


def test_r6_negative_cost_is_refused():
    with pytest.raises(RuleError):
        purchase_total([(1, D("-1"))])


# ---------------------------------------------------------------- R7: cancel purchase


def test_r7_unused_purchase_can_be_cancelled():
    check_can_cancel_purchase(True, [(5, 5), (2, 2)])


def test_s10_used_purchase_cannot_be_cancelled():
    """S10 (R7): one unit of the invoice was already sold -> cancel refused."""
    with pytest.raises(RuleError) as err:
        check_can_cancel_purchase(True, [(5, 4), (2, 2)])
    assert err.value.rule == "R7"
    assert err.value.http_status == 409


def test_r7_cancelled_purchase_cannot_be_cancelled_again():
    with pytest.raises(RuleError):
        check_can_cancel_purchase(False, [(5, 5)])


def test_low_stock_flag():
    assert is_low_stock(2, 2)
    assert not is_low_stock(3, 2)
