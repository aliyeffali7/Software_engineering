"""R10 report rules, without a database."""

from datetime import date
from decimal import Decimal as D

import pytest

from core.errors import RuleError
from reports import rules


def row(month, total, cost, services=D("0"), mechanic="Rəşad", lines=()):
    return rules.OrderRow(month, D(total), D(cost), D(services), mechanic, tuple(lines))


def test_month_keys_cross_the_year():
    assert rules.month_keys(date(2026, 2, 10), 4) == [(2025, 11), (2025, 12), (2026, 1), (2026, 2)]


@pytest.mark.parametrize("months", [0, 25, -1])
def test_s17_period_outside_1_to_24_months_is_refused(months):
    with pytest.raises(RuleError) as err:
        rules.check_months(months)
    assert err.value.rule == "R10"


def test_s16_monthly_sums_and_zero_months():
    keys = [(2026, 10), (2026, 11), (2026, 12)]
    rows = [row((2026, 10), "100", "40"), row((2026, 10), "50", "10"), row((2026, 12), "30", "5")]
    data = rules.monthly(rows, keys, {(2026, 12): D("20")})
    assert [m["orders"] for m in data] == [2, 0, 1]
    assert data[0]["revenue"] == D("150")
    assert data[0]["profit"] == D("100")
    assert data[1]["revenue"] == D("0")
    assert data[2]["collected"] == D("20")
    assert data[2]["label"] == "Dek 2026"


def test_rows_outside_the_period_are_ignored():
    data = rules.monthly([row((2025, 1), "100", "0")], [(2026, 1)])
    assert data[0]["orders"] == 0


def test_top_products_sorted_by_quantity_then_revenue():
    rows = [
        row((2026, 1), "0", "0", lines=[("OF", "Filtr", 3, D("54"), D("32"))]),
        row(
            (2026, 1),
            "0",
            "0",
            lines=[("OF", "Filtr", 1, D("18"), D("12")), ("MO", "Yağ", 4, D("300"), D("200"))],
        ),
        row((2026, 1), "0", "0", lines=[("SP", "Şam", 4, D("48"), D("24"))]),
    ]
    top = rules.top_products(rows, limit=2)
    assert [p["code"] for p in top] == ["MO", "OF"]
    assert top[1]["quantity"] == 4
    assert top[1]["profit"] == D("28")


def test_mechanics_busiest_first_and_unassigned_named():
    rows = [
        row((2026, 1), "10", "0", "10", "Aynur"),
        row((2026, 1), "20", "0", "5", "Rəşad"),
        row((2026, 1), "30", "0", "30", "Rəşad"),
        row((2026, 1), "5", "0", "5", None),
    ]
    data = rules.mechanics(rows)
    assert [m["mechanic"] for m in data] == ["Rəşad", "Aynur", "Təyin olunmayıb"]
    assert data[0]["orders"] == 2
    assert data[0]["services"] == D("35")
