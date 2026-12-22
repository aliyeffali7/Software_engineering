"""Integration tests: editing orders, customers and products, and the paged order list."""

from decimal import Decimal as D

import pytest

from customers.models import Customer
from orders import services as orders
from orders.models import Order
from warehouse import services as warehouse
from warehouse.models import Product
from warehouse.serializers import ProductSerializer

pytestmark = [pytest.mark.integration, pytest.mark.django_db]


def test_us5_order_list_is_paged_and_reaches_every_order(admin_client, customer):
    Order.objects.bulk_create([Order(customer=customer) for _ in range(120)])
    seen = []
    for page, size in ((1, 50), (2, 50), (3, 20), (4, 0)):
        res = admin_client.get(f"/api/orders/?page={page}")
        assert res["X-Total-Count"] == "120"
        assert len(res.json()) == size
        seen += [o["id"] for o in res.json()]
    assert len(set(seen)) == 120


@pytest.mark.parametrize("page", ["abc", "0", "-1", "²"])
def test_order_list_bad_page_falls_back_to_first(admin_client, customer, page):
    Order.objects.create(customer=customer)
    assert len(admin_client.get("/api/orders/", {"page": page}).json()) == 1


def test_order_list_huge_page_is_empty(admin_client, customer):
    Order.objects.create(customer=customer)
    res = admin_client.get("/api/orders/", {"page": "9" * 30})
    assert (res.status_code, res.json()) == (200, [])


def test_r8_total_count_covers_only_own_orders(mechanic_client, mechanic, customer):
    Order.objects.create(customer=customer, mechanic=mechanic)
    Order.objects.create(customer=customer)
    assert mechanic_client.get("/api/orders/")["X-Total-Count"] == "1"


def test_odd_search_values_do_not_crash(admin_client, customer):
    assert admin_client.get("/api/orders/", {"q": "²"}).json() == []
    assert admin_client.get("/api/warehouse/movements/", {"product": "abc"}).json() == []


def test_too_long_texts_are_refused(admin_client, customer, supplier, filter_product):
    order = Order.objects.create(customer=customer)
    line = {"product": filter_product.pk, "quantity": 1, "unit_cost": "1"}
    calls = [
        (admin_client.post, "/api/orders/", {"customer": customer.pk, "complaint": "x" * 501}),
        (admin_client.patch, f"/api/orders/{order.pk}/", {"complaint": "x" * 501}),
        (
            admin_client.post,
            "/api/warehouse/purchases/",
            {"supplier": supplier.pk, "invoice_no": "x" * 61, "lines": [line]},
        ),
        (
            admin_client.post,
            f"/api/warehouse/products/{filter_product.pk}/write-off/",
            {"quantity": 1, "note": "x" * 301},
        ),
    ]
    for method, url, body in calls:
        assert method(url, body, format="json").status_code == 400, url


def test_us5_admin_changes_mechanic_of_open_order(admin_client, customer, mechanic):
    order = Order.objects.create(customer=customer)
    res = admin_client.patch(
        f"/api/orders/{order.pk}/", {"mechanic": mechanic.pk, "complaint": "Səs"}, format="json"
    )
    assert res.status_code == 200
    assert (res.json()["mechanic"], res.json()["complaint"]) == (mechanic.pk, "Səs")


def test_r4_completed_order_refuses_mechanic_change(admin_client, customer, mechanic):
    order = Order.objects.create(customer=customer)
    orders.add_service(order.pk, "Baxış", D("10"))
    orders.complete(order.pk)
    res = admin_client.patch(f"/api/orders/{order.pk}/", {"mechanic": mechanic.pk}, format="json")
    assert (res.status_code, res.json()["rule"]) == (409, "R4")


def test_us4_customer_edit_and_phone_conflict(admin_client, customer):
    other = Customer.objects.create(full_name="Leyla", phone="+994500000002")
    url = f"/api/customers/{customer.pk}/"
    same_phone = {"full_name": "Murad H.", "phone": customer.phone}
    assert admin_client.patch(url, same_phone, format="json").status_code == 200
    assert admin_client.patch(url, {"phone": other.phone}, format="json").status_code == 409


def test_us1_product_edit_and_code_conflict(admin_client, filter_product):
    other = Product.objects.create(name="Şam", code="SP-1", sell_price=D("5"))
    url = f"/api/warehouse/products/{filter_product.pk}/"
    res = admin_client.patch(url, {"code": "OF-1", "sell_price": "21.50"}, format="json")
    assert (res.status_code, res.json()["sell_price"]) == (200, "21.50")
    assert admin_client.patch(url, {"code": other.code}, format="json").status_code == 409


def test_r1_product_edit_never_restores_stale_stock(filter_product):
    """The edit form was loaded with 5 in stock, then an order took 4."""
    stale = Product.objects.get(pk=filter_product.pk)
    warehouse.take_stock(filter_product.pk, 4)
    form = ProductSerializer(stale, data={"sell_price": "20"}, partial=True)
    form.is_valid(raise_exception=True)
    assert form.save().stock_quantity == 1
    filter_product.refresh_from_db()
    assert (filter_product.stock_quantity, filter_product.sell_price) == (1, D("20"))
