"""S9: two requests want the last unit at the same moment.

Needs real PostgreSQL: each thread opens its own database connection and its
own transaction. `select_for_update()` on the product row makes the second
transaction wait; when it continues it sees stock 0 and gets rule R1.
"""

import threading
from decimal import Decimal as D

import pytest
from django.db import connection

from core.errors import RuleError
from customers.models import Customer
from orders import services as orders
from orders.models import OrderProduct
from warehouse import services as warehouse
from warehouse.models import Product, ProductBatch, Supplier

pytestmark = [pytest.mark.integration, pytest.mark.django_db(transaction=True)]


def test_s9_only_one_of_two_parallel_orders_gets_the_last_unit():
    supplier = Supplier.objects.create(name="S")
    product = Product.objects.create(name="Son filtr", code="LAST-1", sell_price=D("18"))
    warehouse.create_purchase(supplier, [(product, 1, D("10"))])
    customer = Customer.objects.create(full_name="A", phone="+994000000009")
    order_a = orders.create_order(customer)
    order_b = orders.create_order(customer)

    barrier = threading.Barrier(2)
    results = []

    def worker(order_id):
        try:
            barrier.wait()  # both threads start the transaction together
            orders.add_product(order_id, product.pk, 1)
            results.append("ok")
        except RuleError as exc:
            results.append(exc.rule)
        finally:
            connection.close()  # each thread has its own connection

    threads = [threading.Thread(target=worker, args=(o.pk,)) for o in (order_a, order_b)]
    for t in threads:
        t.start()
    for t in threads:
        t.join(timeout=20)

    assert sorted(results) == ["R1", "ok"]
    product.refresh_from_db()
    assert product.stock_quantity == 0
    assert ProductBatch.objects.get(product=product).remaining_quantity == 0
    assert OrderProduct.objects.filter(product=product).count() == 1


def test_s9_many_parallel_requests_never_oversell():
    supplier = Supplier.objects.create(name="S2")
    product = Product.objects.create(name="Şam", code="SP-X", sell_price=D("12"))
    warehouse.create_purchase(supplier, [(product, 3, D("6"))])
    customer = Customer.objects.create(full_name="B", phone="+994000000010")
    order_ids = [orders.create_order(customer).pk for _ in range(6)]

    barrier = threading.Barrier(len(order_ids))
    results = []

    def worker(order_id):
        try:
            barrier.wait()
            orders.add_product(order_id, product.pk, 1)
            results.append("ok")
        except RuleError as exc:
            results.append(exc.rule)
        finally:
            connection.close()

    threads = [threading.Thread(target=worker, args=(o,)) for o in order_ids]
    for t in threads:
        t.start()
    for t in threads:
        t.join(timeout=30)

    assert results.count("ok") == 3
    assert results.count("R1") == 3
    product.refresh_from_db()
    assert product.stock_quantity == 0


def test_s15_two_parallel_payments_never_overpay(admin):
    """Two cashiers take the full debt at the same moment: only one payment is saved."""
    from payments import services as payments
    from payments.models import CustomerPayment

    customer = Customer.objects.create(full_name="C", phone="+994000000011")
    order = orders.create_order(customer)
    orders.add_service(order.pk, "Baxış", D("100"))
    orders.complete(order.pk)

    barrier = threading.Barrier(2)
    results = []

    def worker():
        try:
            barrier.wait()
            payments.add_payment(order.pk, D("100"))
            results.append("ok")
        except RuleError as exc:
            results.append(exc.rule)
        finally:
            connection.close()

    threads = [threading.Thread(target=worker) for _ in range(2)]
    for t in threads:
        t.start()
    for t in threads:
        t.join(timeout=20)

    assert sorted(results) == ["R9", "ok"]
    assert CustomerPayment.objects.filter(order=order).count() == 1
