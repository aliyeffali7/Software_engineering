"""Integration tests: real HTTP requests against a real PostgreSQL database."""

from decimal import Decimal as D

import pytest

from orders.models import Order
from warehouse.models import ProductBatch, Purchase, StockMovement

pytestmark = [pytest.mark.integration, pytest.mark.django_db]


def batches(product):
    return list(
        ProductBatch.objects.filter(product=product)
        .order_by("received_at", "id")
        .values_list("remaining_quantity", flat=True)
    )


def new_order(client, customer, mechanic=None):
    body = {"customer": customer.pk, "complaint": "Baxış"}
    if mechanic:
        body["mechanic"] = mechanic.pk
    res = client.post("/api/orders/", body, format="json")
    assert res.status_code == 201, res.content
    return res.json()["id"]


# ---------------------------------------------------------------- infrastructure


def test_health_checks_database(client):
    res = client.get("/health")
    assert res.status_code == 200
    assert res.json() == {"status": "ok", "database": "ok"}


def test_login_with_email_returns_jwt(client, admin):
    res = client.post(
        "/api/auth/login/", {"email": "admin@test.az", "password": "pass12345"}, format="json"
    )
    assert res.status_code == 200
    assert "access" in res.json()


def test_requests_without_token_are_refused(client):
    assert client.get("/api/orders/").status_code == 401


# ---------------------------------------------------------------- US-1, US-4: catalogue


def test_us1_duplicate_product_code_is_conflict(admin_client, filter_product):
    res = admin_client.post(
        "/api/warehouse/products/",
        {"name": "Başqa", "code": "OF-1", "sell_price": "5"},
        format="json",
    )
    assert res.status_code == 409


def test_us4_duplicate_customer_phone_is_conflict(admin_client, customer):
    res = admin_client.post(
        "/api/customers/", {"full_name": "Kimsə", "phone": customer.phone}, format="json"
    )
    assert res.status_code == 409


def test_us4_customer_search_by_plate(admin_client, customer):
    res = admin_client.get("/api/customers/?q=10AA")
    assert [c["id"] for c in res.json()] == [customer.pk]


# ---------------------------------------------------------------- US-2, US-3: purchases (R6)


def test_us2_purchase_adds_batch_stock_and_debt(admin_client, supplier, filter_product):
    res = admin_client.post(
        "/api/warehouse/purchases/",
        {
            "supplier": supplier.pk,
            "paid_amount": "30",
            "lines": [{"product": filter_product.pk, "quantity": 10, "unit_cost": "10"}],
        },
        format="json",
    )
    assert res.status_code == 201, res.content
    assert res.json()["debt"] == "70.00"
    filter_product.refresh_from_db()
    assert filter_product.stock_quantity == 15
    assert batches(filter_product) == [2, 3, 10]


def test_us3_paying_more_than_debt_is_refused(admin_client, supplier, filter_product):
    purchase = Purchase.objects.filter(supplier=supplier).first()  # 3 x 12 = 36, unpaid
    res = admin_client.post(f"/api/warehouse/purchases/{purchase.pk}/pay/", {"amount": "40"})
    assert res.status_code == 400
    assert res.json()["rule"] == "R6"
    res = admin_client.post(f"/api/warehouse/purchases/{purchase.pk}/pay/", {"amount": "36"})
    assert res.status_code == 200
    assert res.json()["debt"] == "0.00"


def test_supplier_list_shows_total_debt(admin_client, filter_product):
    res = admin_client.get("/api/warehouse/suppliers/")
    assert res.json()[0]["debt"] == "56.00"  # 2x10 + 3x12, nothing paid


# ---------------------------------------------------------------- US-6: parts on an order (R1, R2)


def test_us6_part_uses_fifo_cost(admin_client, customer, filter_product):
    order_id = new_order(admin_client, customer)
    res = admin_client.post(
        f"/api/orders/{order_id}/products/",
        {"product": filter_product.pk, "quantity": 3},
        format="json",
    )
    assert res.status_code == 201, res.content
    line = res.json()["products"][0]
    assert line["cost_total"] == "32.00"  # 2 x 10 + 1 x 12
    assert line["unit_price"] == "18.00"
    assert batches(filter_product) == [0, 2]
    filter_product.refresh_from_db()
    assert filter_product.stock_quantity == 2


def test_s1_api_refuses_more_than_stock(admin_client, customer, filter_product):
    order_id = new_order(admin_client, customer)
    res = admin_client.post(
        f"/api/orders/{order_id}/products/",
        {"product": filter_product.pk, "quantity": 6},
        format="json",
    )
    assert res.status_code == 400
    assert res.json()["rule"] == "R1"
    assert batches(filter_product) == [2, 3]
    assert not Order.objects.get(pk=order_id).products.exists()


# ---------------------------------------------------------------- US-7: returns (R3)


def test_s3_removed_part_returns_to_same_batches(admin_client, customer, filter_product):
    """S3 (R3): line took 2 @10 + 1 @12. After removal, both batches are full again."""
    order_id = new_order(admin_client, customer)
    res = admin_client.post(
        f"/api/orders/{order_id}/products/",
        {"product": filter_product.pk, "quantity": 3},
        format="json",
    )
    line_id = res.json()["products"][0]["id"]
    res = admin_client.delete(f"/api/orders/{order_id}/products/{line_id}/")
    assert res.status_code == 200
    assert batches(filter_product) == [2, 3]
    filter_product.refresh_from_db()
    assert filter_product.stock_quantity == 5
    kinds = list(
        StockMovement.objects.filter(order_product_id=line_id).values_list("kind", "quantity")
    )
    assert sorted(kinds) == sorted(
        [("ORDER_OUT", -2), ("ORDER_OUT", -1), ("ORDER_RETURN", 1), ("ORDER_RETURN", 2)]
    )


def test_us7_cancel_order_returns_all_parts(admin_client, customer, filter_product):
    order_id = new_order(admin_client, customer)
    admin_client.post(
        f"/api/orders/{order_id}/products/",
        {"product": filter_product.pk, "quantity": 4},
        format="json",
    )
    res = admin_client.post(f"/api/orders/{order_id}/cancel/")
    assert res.json()["status"] == "CANCELLED"
    assert batches(filter_product) == [2, 3]


# ---------------------------------------------------------------- US-8: complete / reopen (R4, R5)


def test_s4_completed_order_refuses_new_parts(admin_client, customer, filter_product):
    order_id = new_order(admin_client, customer)
    admin_client.post(
        f"/api/orders/{order_id}/services/", {"name": "Yağ dəyişmə", "price": "20"}, format="json"
    )
    res = admin_client.post(f"/api/orders/{order_id}/complete/")
    assert res.status_code == 200
    assert res.json()["status"] == "COMPLETED"

    res = admin_client.post(
        f"/api/orders/{order_id}/products/",
        {"product": filter_product.pk, "quantity": 1},
        format="json",
    )
    assert res.status_code == 409
    assert res.json()["rule"] == "R4"
    assert batches(filter_product) == [2, 3]


def test_us8_reopen_then_edit(admin_client, customer):
    order_id = new_order(admin_client, customer)
    admin_client.post(
        f"/api/orders/{order_id}/services/", {"name": "Diaqnostika", "price": "15"}, format="json"
    )
    admin_client.post(f"/api/orders/{order_id}/complete/")
    res = admin_client.post(f"/api/orders/{order_id}/reopen/")
    assert res.json()["status"] == "OPEN"
    res = admin_client.post(f"/api/orders/{order_id}/discount/", {"discount": "5"})
    assert res.json()["totals"]["total"] == "10.00"


def test_s7_empty_order_cannot_be_completed(admin_client, customer):
    order_id = new_order(admin_client, customer)
    res = admin_client.post(f"/api/orders/{order_id}/complete/")
    assert res.status_code == 400
    assert res.json()["rule"] == "R5"


def test_s6_discount_above_total_is_refused(admin_client, customer):
    order_id = new_order(admin_client, customer)
    admin_client.post(
        f"/api/orders/{order_id}/services/", {"name": "Diaqnostika", "price": "15"}, format="json"
    )
    res = admin_client.post(f"/api/orders/{order_id}/discount/", {"discount": "16"})
    assert res.status_code == 400
    assert res.json()["rule"] == "R5"


def test_profit_counts_on_dashboard(admin_client, customer, filter_product):
    order_id = new_order(admin_client, customer)
    admin_client.post(
        f"/api/orders/{order_id}/products/",
        {"product": filter_product.pk, "quantity": 3},
        format="json",
    )
    admin_client.post(f"/api/orders/{order_id}/complete/")
    res = admin_client.get("/api/dashboard/")
    body = res.json()
    assert body["month_revenue"] == "54.00"  # 3 x 18
    assert body["month_profit"] == "22.00"  # 54 - 32 FIFO cost
    assert body["stock_value"] == "24.00"  # 2 left x 12


# ---------------------------------------------------------------- R7: cancel purchase


def test_s10_used_purchase_cannot_be_cancelled(admin_client, customer, filter_product):
    first = Purchase.objects.order_by("id").first()  # the 2 @ 10 batch
    order_id = new_order(admin_client, customer)
    admin_client.post(
        f"/api/orders/{order_id}/products/",
        {"product": filter_product.pk, "quantity": 1},
        format="json",
    )
    res = admin_client.post(f"/api/warehouse/purchases/{first.pk}/cancel/")
    assert res.status_code == 409
    assert res.json()["rule"] == "R7"


def test_r7_unused_purchase_is_cancelled_and_stock_leaves(admin_client, filter_product):
    last = Purchase.objects.order_by("id").last()  # the 3 @ 12 batch, untouched
    res = admin_client.post(f"/api/warehouse/purchases/{last.pk}/cancel/")
    assert res.status_code == 200
    assert res.json()["status"] == "CANCELLED"
    filter_product.refresh_from_db()
    assert filter_product.stock_quantity == 2


# ---------------------------------------------------------------- R8: mechanic


def test_s11_mechanic_sees_only_own_orders_without_costs(
    admin_client, mechanic_client, mechanic, other_mechanic, customer, filter_product
):
    """S11 (R8)."""
    own = new_order(admin_client, customer, mechanic)
    other = new_order(admin_client, customer, other_mechanic)
    admin_client.post(
        f"/api/orders/{own}/products/", {"product": filter_product.pk, "quantity": 1}, format="json"
    )

    listed = [o["id"] for o in mechanic_client.get("/api/orders/").json()]
    assert listed == [own]
    assert mechanic_client.get(f"/api/orders/{other}/").status_code == 404

    body = mechanic_client.get(f"/api/orders/{own}/").json()
    assert "cost_total" not in body["products"][0]
    assert "profit" not in body["totals"] and "cost" not in body["totals"]


def test_r8_mechanic_cannot_open_admin_endpoints(mechanic_client, filter_product):
    assert mechanic_client.get("/api/warehouse/purchases/").status_code == 403
    assert (
        mechanic_client.get(f"/api/warehouse/products/{filter_product.pk}/batches/").status_code
        == 403
    )
    assert mechanic_client.get("/api/dashboard/").status_code == 403


def test_r8_mechanic_can_add_part_to_own_order(
    admin_client, mechanic_client, mechanic, customer, filter_product
):
    own = new_order(admin_client, customer, mechanic)
    res = mechanic_client.post(
        f"/api/orders/{own}/products/", {"product": filter_product.pk, "quantity": 1}, format="json"
    )
    assert res.status_code == 201
    assert "cost_total" not in res.json()["products"][0]


def test_s5_mechanic_cannot_reopen(admin_client, mechanic_client, mechanic, customer):
    own = new_order(admin_client, customer, mechanic)
    admin_client.post(f"/api/orders/{own}/services/", {"name": "X", "price": "5"}, format="json")
    admin_client.post(f"/api/orders/{own}/complete/")
    res = mechanic_client.post(f"/api/orders/{own}/reopen/")
    assert res.status_code == 403
    assert res.json()["rule"] == "R4"


def test_write_off_uses_fifo(admin_client, filter_product):
    res = admin_client.post(
        f"/api/warehouse/products/{filter_product.pk}/write-off/", {"quantity": 1, "note": "Sınıb"}
    )
    assert res.status_code == 201
    assert res.json()["cost"] == "10.00"
    assert D(batches(filter_product)[0]) == 1
