"""Demo data so the app is usable right after `docker compose up`.

Runs only on an empty database, so it is safe to call on every start.
First six months of invented history (core.demo_history), then the small fixed
set of records that docs/defense-guide.md walks through.
"""

from decimal import Decimal

from django.core.management.base import BaseCommand
from django.db import transaction

from accounts.models import User
from core.demo_history import History
from customers.models import Customer
from orders import services as orders
from payments import services as payments
from payments.models import CustomerPayment
from warehouse import services as warehouse
from warehouse.models import Product, Supplier

D = Decimal


class Command(BaseCommand):
    help = "Boş bazaya demo məlumatlar yazır (rəhbər, ustalar, məhsullar, alışlar, sifarişlər)."

    def add_arguments(self, parser):
        parser.add_argument(
            "--no-history", action="store_true", help="6 aylıq tarixçəni yaratma (sürətli)."
        )

    @transaction.atomic
    def handle(self, *args, **options):
        if User.objects.exists():
            self.stdout.write("Bazada artıq istifadəçi var, demo məlumat yazılmadı.")
            return

        admin = User.objects.create_superuser(
            "admin@servo.az", "admin12345", first_name="Əli", last_name="Rəhbər"
        )
        rashad = User.objects.create_user(
            "rashad@servo.az", "usta12345", first_name="Rəşad", last_name="Usta"
        )
        aynur = User.objects.create_user(
            "aynur@servo.az", "usta12345", first_name="Aynur", last_name="Usta"
        )
        elvin = User.objects.create_user(
            "elvin@servo.az", "usta12345", first_name="Elvin", last_name="Usta"
        )

        if not options["no_history"]:
            History(
                admin,
                [rashad, aynur, elvin],
                reserved_phones={"+994501234567", "+994707654321"},
            ).run()

        auto = Supplier.objects.create(name="AutoParts MMC", phone="+994501112233")
        oil = Supplier.objects.create(name="Yağ Mərkəzi", phone="+994552223344")

        filt = Product.objects.create(name="Yağ filtri", code="OF-100", sell_price=D("18"))
        motor_oil = Product.objects.create(
            name="Mühərrik yağı 5W-30 (4L)", code="MO-530", sell_price=D("75")
        )
        pads = Product.objects.create(
            name="Əyləc bəndi (ön)", code="BP-200", sell_price=D("60"), low_stock_threshold=3
        )
        plug = Product.objects.create(name="Alışdırma şamı", code="SP-10", sell_price=D("12"))

        # Two purchases at different costs, so FIFO is visible in the batches.
        warehouse.create_purchase(
            auto,
            [(filt, 5, D("10")), (pads, 4, D("35")), (plug, 8, D("6"))],
            paid_amount=D("100"),
            user=admin,
            invoice_no="AP-001",
        )
        warehouse.create_purchase(oil, [(motor_oil, 6, D("50"))], paid_amount=D("300"), user=admin)
        warehouse.create_purchase(
            auto, [(filt, 5, D("12"))], paid_amount=D("0"), user=admin, invoice_no="AP-002"
        )

        c1 = Customer.objects.create(
            full_name="Murad Həsənov",
            phone="+994501234567",
            car_brand="Toyota",
            car_model="Prius",
            plate="10-AA-123",
        )
        Customer.objects.create(
            full_name="Leyla Quliyeva",
            phone="+994707654321",
            car_brand="Hyundai",
            car_model="Elantra",
            plate="90-BB-456",
        )

        order = orders.create_order(c1, mechanic=rashad, complaint="Yağ dəyişmə və baxış")
        orders.add_service(order.pk, "Yağ dəyişmə", D("20"))
        orders.add_product(order.pk, motor_oil.pk, 1)
        orders.add_product(order.pk, filt.pk, 1)
        orders.complete(order.pk)
        # Customer paid part at pick-up: the rest is the debt shown in the demo (R9).
        payments.add_payment(order.pk, D("50"), CustomerPayment.Method.CASH, user=admin)

        open_order = orders.create_order(c1, mechanic=rashad, complaint="Əyləcdən səs gəlir")
        orders.add_service(open_order.pk, "Əyləc bəndlərinin dəyişməsi", D("30"))

        self.stdout.write(
            self.style.SUCCESS(
                "Demo hazırdır. Rəhbər: admin@servo.az / admin12345, "
                "usta: rashad@servo.az / usta12345"
            )
        )
