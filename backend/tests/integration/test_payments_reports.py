"""Payments (R9) and reports (R10) through the API."""

from decimal import Decimal as D

import pytest

from orders import services as orders
from payments import services as payments

pytestmark = [pytest.mark.integration, pytest.mark.django_db]


def completed_order(customer, admin, price="100", with_part=None):
    order = orders.create_order(customer, complaint="Baxış")
    orders.add_service(order.pk, "Diaqnostika", D(price))
    if with_part:
        orders.add_product(order.pk, with_part.pk, 3)
    orders.complete(order.pk)
    return order


def test_s12_partial_payment_leaves_debt(admin_client, admin, customer):
    order = completed_order(customer, admin)
    res = admin_client.post(f"/api/payments/orders/{order.pk}/", {"amount": "60"}, format="json")
    assert res.status_code == 201, res.content
    body = res.json()
    assert (body["paid"], body["debt"], body["status"]) == ("60.00", "40.00", "PARTIAL")

    res = admin_client.post(f"/api/payments/orders/{order.pk}/", {"amount": "50"}, format="json")
    assert res.status_code == 400
    assert res.json()["rule"] == "R9"

    res = admin_client.post(
        f"/api/payments/orders/{order.pk}/", {"amount": "40", "method": "CARD"}, format="json"
    )
    assert res.json()["status"] == "PAID"
    assert [p["method"] for p in res.json()["payments"]] == ["CARD", "CASH"]


def test_order_json_shows_payment_status(admin_client, admin, customer):
    order = completed_order(customer, admin)
    payments.add_payment(order.pk, D("30"))
    body = admin_client.get(f"/api/orders/{order.pk}/").json()
    assert body["payment"]["status"] == "PARTIAL"
    assert body["payment"]["debt"] == "70.00"


def test_s13_open_order_refuses_payment(admin_client, customer):
    order = orders.create_order(customer)
    orders.add_service(order.pk, "Yağ dəyişmə", D("20"))
    res = admin_client.post(f"/api/payments/orders/{order.pk}/", {"amount": "10"}, format="json")
    assert res.status_code == 409
    assert res.json()["rule"] == "R9"


def test_s14_paid_order_cannot_be_reopened(admin_client, admin, customer):
    order = completed_order(customer, admin)
    payments.add_payment(order.pk, D("10"))
    res = admin_client.post(f"/api/orders/{order.pk}/reopen/")
    assert res.status_code == 409
    assert res.json()["rule"] == "R9"


def test_us12_debts_list_and_dashboard(admin_client, admin, customer):
    paid = completed_order(customer, admin, "50")
    payments.add_payment(paid.pk, D("50"))
    owing = completed_order(customer, admin, "80")
    payments.add_payment(owing.pk, D("20"))
    body = admin_client.get("/api/payments/debts/").json()
    assert body["total_debt"] == "60.00"
    assert [o["order"] for o in body["orders"]] == [owing.pk]

    dash = admin_client.get("/api/dashboard/").json()
    assert dash["customer_debt"] == "60.00"
    assert dash["month_collected"] == "70.00"


def test_r8_mechanic_cannot_see_payments_or_reports(mechanic_client, admin, customer):
    order = completed_order(customer, admin)
    assert mechanic_client.get(f"/api/payments/orders/{order.pk}/").status_code == 403
    assert mechanic_client.get("/api/payments/debts/").status_code == 403
    assert mechanic_client.get("/api/reports/monthly/").status_code == 403


def test_s16_report_counts_only_completed_orders(admin_client, admin, customer, filter_product):
    completed_order(customer, admin, "100", with_part=filter_product)  # parts: 2×10 + 1×12
    still_open = orders.create_order(customer)
    orders.add_service(still_open.pk, "Baxış", D("500"))
    cancelled = orders.create_order(customer)
    orders.add_service(cancelled.pk, "Baxış", D("700"))
    orders.cancel(cancelled.pk)

    months = admin_client.get("/api/reports/monthly/?months=3").json()["months"]
    assert len(months) == 3
    now = months[-1]
    assert now["orders"] == 1
    assert now["revenue"] == "154.00"  # 100 service + 3 × 18
    assert now["profit"] == "122.00"  # 154 − FIFO cost 32

    top = admin_client.get("/api/reports/top-products/").json()["products"]
    assert top[0]["code"] == "OF-1"
    assert top[0]["quantity"] == 3

    mech = admin_client.get("/api/reports/mechanics/").json()["mechanics"]
    assert mech[0]["orders"] == 1


def test_s17_report_period_is_limited(admin_client):
    res = admin_client.get("/api/reports/monthly/?months=30")
    assert res.status_code == 400
    assert res.json()["rule"] == "R10"
    assert admin_client.get("/api/reports/monthly/?months=abc").status_code == 400
