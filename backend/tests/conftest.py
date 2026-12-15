from decimal import Decimal as D

import pytest
from rest_framework.test import APIClient

from accounts.models import User
from customers.models import Customer
from warehouse import services as warehouse
from warehouse.models import Product, Supplier


@pytest.fixture
def admin(db):
    return User.objects.create_user("admin@test.az", "pass12345", role=User.Role.ADMIN)


@pytest.fixture
def mechanic(db):
    return User.objects.create_user("usta1@test.az", "pass12345", first_name="Rəşad")


@pytest.fixture
def other_mechanic(db):
    return User.objects.create_user("usta2@test.az", "pass12345", first_name="Aynur")


def _client(user):
    client = APIClient()
    client.force_authenticate(user)
    return client


@pytest.fixture
def admin_client(admin):
    return _client(admin)


@pytest.fixture
def mechanic_client(mechanic):
    return _client(mechanic)


@pytest.fixture
def customer(db):
    return Customer.objects.create(full_name="Murad", phone="+994500000001", plate="10AA123")


@pytest.fixture
def supplier(db):
    return Supplier.objects.create(name="AutoParts")


@pytest.fixture
def filter_product(db, supplier, admin):
    """Two batches: 2 units at 10 AZN (older), then 3 units at 12 AZN."""
    product = Product.objects.create(name="Yağ filtri", code="OF-1", sell_price=D("18"))
    warehouse.create_purchase(supplier, [(product, 2, D("10"))], user=admin)
    warehouse.create_purchase(supplier, [(product, 3, D("12"))], user=admin)
    product.refresh_from_db()
    return product
