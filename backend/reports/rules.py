"""Report rules (R10) as pure functions. Tested in tests/unit/test_report_rules.py.

R10. Reports count only COMPLETED orders, by the month they were completed in
(Baku time). Revenue is the order total after discount, profit uses the FIFO
cost of the parts (R2). Open and cancelled orders are never counted.
"""

from dataclasses import dataclass, field
from datetime import date
from decimal import Decimal

from core.errors import RuleError

ZERO = Decimal("0")
MAX_MONTHS = 24
AZ_MONTHS = ["Yan", "Fev", "Mar", "Apr", "May", "İyn", "İyl", "Avq", "Sen", "Okt", "Noy", "Dek"]


@dataclass(frozen=True)
class OrderRow:
    """One completed order, already reduced to the numbers a report needs."""

    month: tuple  # (year, month) of completion, local time
    total: Decimal
    cost: Decimal
    services: Decimal
    mechanic: str | None
    lines: tuple = field(default=())  # (code, name, quantity, revenue, cost)


def check_months(months):
    """R10. A report covers 1 to 24 months."""
    if not isinstance(months, int) or months < 1 or months > MAX_MONTHS:
        raise RuleError("R10", f"Hesabat dövrü 1 ilə {MAX_MONTHS} ay arasında olmalıdır.")
    return months


def month_keys(today: date, months: int):
    """The last `months` calendar months, oldest first, ending with today's month."""
    year, month = today.year, today.month
    keys = []
    for _ in range(months):
        keys.append((year, month))
        month -= 1
        if month == 0:
            year, month = year - 1, 12
    return list(reversed(keys))


def month_label(key):
    year, month = key
    return f"{AZ_MONTHS[month - 1]} {year}"


def monthly(rows, keys, collected=None):
    """Revenue, cost, profit and order count per month. Months with no orders show zeros."""
    collected = collected or {}
    buckets = {k: {"orders": 0, "revenue": ZERO, "cost": ZERO} for k in keys}
    for row in rows:
        b = buckets.get(row.month)
        if b is None:
            continue
        b["orders"] += 1
        b["revenue"] += row.total
        b["cost"] += row.cost
    return [
        {
            "month": f"{k[0]}-{k[1]:02d}",
            "label": month_label(k),
            "orders": b["orders"],
            "revenue": b["revenue"],
            "cost": b["cost"],
            "profit": b["revenue"] - b["cost"],
            "collected": collected.get(k, ZERO),
        }
        for k, b in buckets.items()
    ]


def top_products(rows, limit=10):
    """Best-selling parts by quantity, then by revenue."""
    acc = {}
    for row in rows:
        for code, name, quantity, revenue, cost in row.lines:
            a = acc.setdefault(
                code, {"code": code, "name": name, "quantity": 0, "revenue": ZERO, "cost": ZERO}
            )
            a["quantity"] += quantity
            a["revenue"] += revenue
            a["cost"] += cost
    items = sorted(acc.values(), key=lambda a: (-a["quantity"], -a["revenue"], a["code"]))
    for a in items:
        a["profit"] = a["revenue"] - a["cost"]
    return items[:limit]


def mechanics(rows):
    """Completed orders and labour revenue per mechanic, busiest first."""
    acc = {}
    for row in rows:
        name = row.mechanic or "Təyin olunmayıb"
        a = acc.setdefault(name, {"mechanic": name, "orders": 0, "services": ZERO, "revenue": ZERO})
        a["orders"] += 1
        a["services"] += row.services
        a["revenue"] += row.total
    return sorted(acc.values(), key=lambda a: (-a["orders"], a["mechanic"]))
