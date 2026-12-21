"""Six months of made-up but realistic history for the demo database.

Every name, phone number and plate here is invented. All changes go through
the real services, so FIFO costs, batches, the stock ledger and supplier debts
are exactly what the app itself would produce. Timestamps are moved into the
past by patching `django.utils.timezone.now` while each step runs.
"""

import random
from contextlib import contextmanager
from datetime import datetime, time, timedelta
from decimal import Decimal
from unittest import mock

from django.utils import timezone

from customers.models import Customer
from orders import services as orders
from orders.models import Order
from payments import services as payments
from payments.models import CustomerPayment
from warehouse import services as warehouse
from warehouse.models import Product, Purchase, Supplier

D = Decimal
DAYS = 180
# Not reordered in the last weeks, so the dashboard has low-stock items to show.
RUNNING_LOW = {"SP-20", "BL-7", "OF-120", "WB-60"}

FIRST_NAMES = [
    "Elçin",
    "Kamran",
    "Rauf",
    "Nicat",
    "Orxan",
    "Ramil",
    "Fuad",
    "Vüqar",
    "Səbuhi",
    "Anar",
    "Tural",
    "Emin",
    "Ceyhun",
    "Rəşid",
    "Zaur",
    "İlkin",
    "Kənan",
    "Samir",
    "Fərid",
    "Elnur",
    "Günay",
    "Nərmin",
    "Aysel",
    "Səbinə",
    "Lalə",
    "Könül",
    "Ülviyyə",
    "Nigar",
    "Fidan",
    "Aytən",
]
LAST_NAMES = [
    "Məmmədov",
    "Əliyev",
    "Hüseynov",
    "Quliyev",
    "İsmayılov",
    "Abbasov",
    "Rzayev",
    "Nəsirov",
    "Kərimov",
    "Cəfərov",
    "Bağırov",
    "Sultanov",
    "Orucov",
    "Mustafayev",
    "Vəliyev",
    "Səfərov",
]
CARS = [
    ("Toyota", "Prius"),
    ("Toyota", "Camry"),
    ("Toyota", "Corolla"),
    ("Hyundai", "Elantra"),
    ("Hyundai", "Accent"),
    ("Hyundai", "Tucson"),
    ("Kia", "Rio"),
    ("Kia", "Sportage"),
    ("Kia", "Optima"),
    ("Chevrolet", "Cruze"),
    ("Chevrolet", "Malibu"),
    ("Lada", "Priora"),
    ("Lada", "Vesta"),
    ("Mercedes-Benz", "E 220"),
    ("BMW", "520i"),
    ("Nissan", "Qashqai"),
    ("Ford", "Fusion"),
    ("Volkswagen", "Passat"),
    ("Honda", "Civic"),
    ("Mitsubishi", "Outlander"),
]
PLATE_REGIONS = ["10", "90", "77", "99", "01", "20", "50", "60"]
PHONE_CODES = ["50", "51", "55", "70", "77", "99"]

# code, name, unit cost, sell price, low-stock threshold, supplier key
PRODUCTS = [
    ("OF-110", "Yağ filtri (Toyota)", 9, 16, 4, "auto"),
    ("OF-120", "Yağ filtri (Hyundai/Kia)", 8, 15, 4, "auto"),
    ("AF-200", "Hava filtri", 12, 22, 3, "auto"),
    ("CF-300", "Salon filtri", 10, 20, 3, "auto"),
    ("FF-400", "Yanacaq filtri", 15, 28, 2, "auto"),
    ("MO-540", "Mühərrik yağı 5W-40 (4L)", 48, 72, 4, "oil"),
    ("MO-1040", "Mühərrik yağı 10W-40 (4L)", 38, 58, 4, "oil"),
    ("GO-75", "Transmissiya yağı 75W-90 (1L)", 14, 24, 3, "oil"),
    ("AC-50", "Antifriz (5L)", 22, 38, 3, "oil"),
    ("BF-10", "Əyləc mayesi DOT4 (1L)", 9, 16, 3, "oil"),
    ("BP-210", "Əyləc bəndi (arxa)", 30, 52, 3, "brake"),
    ("BD-300", "Əyləc diski (ön)", 70, 115, 2, "brake"),
    ("SA-400", "Amortizator (ön)", 85, 140, 2, "brake"),
    ("CV-30", "Şrus (xarici)", 90, 150, 2, "brake"),
    ("SP-20", "Alışdırma şamı (iridium)", 14, 26, 8, "electric"),
    ("BT-60", "Akkumulyator 60Ah", 120, 175, 2, "electric"),
    ("BL-7", "Lampa H7", 4, 9, 6, "electric"),
    ("WB-60", "Şüşə silən (cüt)", 15, 28, 3, "electric"),
    ("TB-500", "Paylayıcı kəmər dəsti", 140, 220, 1, "auto"),
]

SUPPLIERS = {
    "auto": ("Bakı Avto Hissə MMC", "+994124401020"),
    "oil": ("Neft Yağları Ticarət", "+994124402030"),
    "brake": ("Əyləc və Asqı Mərkəzi", "+994124403040"),
    "electric": ("Avto Elektrik Plus", "+994124404050"),
}

# complaint, [(service, price)], [(product code or tuple of choices, quantity)], weight
JOBS = [
    (
        "Planlı yağ dəyişmə",
        [("Yağ dəyişmə", 20)],
        [(("MO-540", "MO-1040"), 1), (("OF-110", "OF-120"), 1)],
        30,
    ),
    (
        "Yağ dəyişmə və filtrlər",
        [("Yağ dəyişmə", 20), ("Filtrlərin dəyişməsi", 15)],
        [(("MO-540", "MO-1040"), 1), (("OF-110", "OF-120"), 1), ("AF-200", 1), ("CF-300", 1)],
        12,
    ),
    ("Əyləcdən səs gəlir", [("Əyləc bəndlərinin dəyişməsi", 30)], [("BP-210", 1)], 10),
    (
        "Əyləc pedalı titrəyir",
        [("Əyləc disklərinin dəyişməsi", 50), ("Əyləc bəndlərinin dəyişməsi", 30)],
        [("BD-300", 2), ("BP-210", 1), ("BF-10", 1)],
        5,
    ),
    ("Mühərrik çətin işə düşür", [("Kompüter diaqnostikası", 30)], [("SP-20", 4)], 7),
    ("Səhər maşın işə düşmür", [("Akkumulyator dəyişmə", 10)], [("BT-60", 1)], 5),
    ("Mühərrik qızır", [("Diaqnostika", 25), ("Antifriz dəyişmə", 20)], [("AC-50", 1)], 6),
    (
        "Asqıdan taqqıltı gəlir",
        [("Asqı diaqnostikası", 25), ("Amortizator dəyişmə", 60)],
        [("SA-400", 2)],
        4,
    ),
    ("Dönəndə taqqıltı", [("Şrus dəyişmə", 50)], [("CV-30", 1)], 3),
    ("Kəmərdən səs gəlir", [("Paylayıcı kəmər dəyişmə", 120)], [("TB-500", 1)], 2),
    ("Fara yanmır", [("Elektrik yoxlanışı", 10)], [("BL-7", 2)], 6),
    ("Kondisionerdən pis qoxu", [("Kondisioner təmizlənməsi", 40)], [("CF-300", 1)], 4),
    ("Sürət qutusu səs salır", [("Transmissiya yağının dəyişməsi", 30)], [("GO-75", 2)], 3),
    ("Qış hazırlığı", [("Ümumi baxış", 25)], [("AC-50", 1), ("WB-60", 1)], 4),
    ("Ümumi baxış", [("Ümumi baxış", 25)], [], 5),
    ("Təkər balansı", [("Təkər balansı", 20)], [], 4),
]


@contextmanager
def at(moment):
    with mock.patch("django.utils.timezone.now", return_value=moment):
        yield


class History:
    def __init__(self, admin, mechanics, reserved_phones, seed=2026):
        self.rng = random.Random(seed)  # noqa: S311 - demo data, not security
        self.admin = admin
        self.mechanics = mechanics
        self.used_phones = set(reserved_phones)
        self.used_names = set()
        self.customers = []
        self.suppliers = {}
        self.products = {}
        self.cost = {}
        self.unpaid = []
        self.owing = []  # completed orders the customer has not fully paid yet
        self.invoice_no = 100

    # ---------------------------------------------------------------- helpers
    def moment(self, day, hour_from=9, hour_to=18):
        tz = timezone.get_current_timezone()
        start = timezone.localdate() - timedelta(days=DAYS - day)
        minutes = self.rng.randint(hour_from * 60, hour_to * 60)
        naive = datetime.combine(start, time(minutes // 60, minutes % 60))
        return timezone.make_aware(naive, tz)

    def phone(self):
        while True:
            p = f"+994{self.rng.choice(PHONE_CODES)}{self.rng.randint(2000000, 9999999)}"
            if p not in self.used_phones:
                self.used_phones.add(p)
                return p

    def new_customer(self):
        while True:
            name = f"{self.rng.choice(FIRST_NAMES)} {self.rng.choice(LAST_NAMES)}"
            female = name.split()[0] in FIRST_NAMES[20:]
            if female:
                name += "a"
            if name not in self.used_names:
                self.used_names.add(name)
                break
        brand, model = self.rng.choice(CARS)
        letters = "".join(self.rng.choice("ABCDEFGHJKLMNPRSTUVXYZ") for _ in range(2))
        customer = Customer.objects.create(
            full_name=name,
            phone=self.phone(),
            car_brand=brand,
            car_model=model,
            plate=f"{self.rng.choice(PLATE_REGIONS)}-{letters}-{self.rng.randint(100, 999)}",
            note="Daimi müştəri" if self.rng.random() < 0.1 else "",
        )
        self.customers.append(customer)
        return customer

    def pick_customer(self):
        if len(self.customers) < 15 or (len(self.customers) < 70 and self.rng.random() < 0.45):
            return self.new_customer()
        return self.rng.choice(self.customers)

    def unit_cost(self, code):
        drift = D(str(round(self.rng.uniform(0.92, 1.12), 2)))
        return (D(self.cost[code]) * drift).quantize(D("0.01"))

    # ---------------------------------------------------------------- warehouse
    def buy(self, supplier_key, items, day):
        with at(self.moment(day, 9, 11)):
            lines = [(self.products[c], q, self.unit_cost(c)) for c, q in items]
            total = sum(q * cost for _, q, cost in lines)
            roll = self.rng.random()
            if roll < 0.6:
                paid = total
            elif roll < 0.85:
                paid = (total * D(str(self.rng.choice([0.3, 0.5, 0.7])))).quantize(D("1"))
            else:
                paid = D("0")
            self.invoice_no += 1
            purchase = warehouse.create_purchase(
                self.suppliers[supplier_key],
                lines,
                paid_amount=paid,
                user=self.admin,
                invoice_no=f"Q-{self.invoice_no}",
            )
        if paid < total:
            self.unpaid.append(purchase.pk)
        return purchase

    def restock(self, day, force=False):
        wanted = {}
        for code, _, _, _, threshold, supplier_key in PRODUCTS:
            if day > DAYS - 35 and code in RUNNING_LOW:
                continue
            product = Product.objects.get(pk=self.products[code].pk)
            if force or product.stock_quantity <= threshold * 2:
                quantity = max(threshold * 4, 6) + self.rng.randint(0, 6)
                wanted.setdefault(supplier_key, []).append((code, quantity))
        for supplier_key, items in wanted.items():
            self.buy(supplier_key, items, day)

    def pay_debts(self, day):
        for purchase_id in list(self.unpaid):
            if self.rng.random() > 0.5:
                continue
            purchase = Purchase.objects.get(pk=purchase_id)
            debt = purchase.debt
            amount = debt if self.rng.random() < 0.6 else (debt / 2).quantize(D("1"))
            if amount <= 0:
                continue
            with at(self.moment(day, 12, 17)):
                warehouse.pay_supplier(purchase_id, amount)
            if amount == debt:
                self.unpaid.remove(purchase_id)

    # ---------------------------------------------------------------- orders
    def stock(self, code):
        return Product.objects.get(pk=self.products[code].pk).stock_quantity

    def make_order(self, day, finish=True):
        complaint, services, parts, _ = self.rng.choices(JOBS, weights=[j[3] for j in JOBS])[0]
        customer = self.pick_customer()
        mechanic = self.rng.choice(self.mechanics)
        start = self.moment(day, 9, 15)
        with at(start):
            order = orders.create_order(customer, mechanic=mechanic, complaint=complaint)
            for name, price in services:
                orders.add_service(order.pk, name, D(price))
            for code, quantity in parts:
                if isinstance(code, tuple):
                    code = self.rng.choice(code)
                if self.stock(code) >= quantity:
                    orders.add_product(order.pk, self.products[code].pk, quantity)

            # Sometimes the wrong part is added and given back (R3).
            if self.rng.random() < 0.06 and self.stock("BL-7") >= 1:
                line = orders.add_product(order.pk, self.products["BL-7"].pk, 1)
                orders.remove_product(order.pk, line.pk)

            if self.rng.random() < 0.2:
                subtotal = orders.totals(order).subtotal
                discount = min(D(self.rng.choice([5, 10, 15])), subtotal)
                orders.set_discount(order.pk, discount)

        if not finish:
            return order

        roll = self.rng.random()
        done = start + timedelta(hours=self.rng.randint(1, 6))
        with at(done):
            if roll < 0.04:
                orders.cancel(order.pk)  # customer changed their mind: parts go back
                return order
            orders.complete(order.pk)
            if roll < 0.06:
                # Admin reopens to add a forgotten service, then completes again (R4).
                orders.reopen(order.pk, self.admin)
                orders.add_service(order.pk, "Əlavə yoxlanış", D(10))
                orders.complete(order.pk)
            self.take_payment(order, first=True)
        return order

    # ---------------------------------------------------------------- customer payments
    def method(self):
        return self.rng.choices(
            [
                CustomerPayment.Method.CASH,
                CustomerPayment.Method.CARD,
                CustomerPayment.Method.TRANSFER,
            ],
            weights=[55, 35, 10],
        )[0]

    def take_payment(self, order, first=False):
        """Most customers pay in full at pick-up; some pay part now and the rest later (R9)."""
        order = Order.objects.prefetch_related("services", "products", "payments").get(pk=order.pk)
        _, _, debt, _ = payments.order_balance(order)
        if debt <= 0:
            return
        roll = self.rng.random()
        if first and roll < 0.1:
            self.owing.append(order.pk)  # nothing paid yet
            return
        if first and roll < 0.22:
            part = (debt * D(str(self.rng.choice([0.3, 0.5, 0.7])))).quantize(D("1"))
            if part > 0:
                payments.add_payment(order.pk, part, self.method(), user=self.admin)
            self.owing.append(order.pk)
            return
        payments.add_payment(order.pk, debt, self.method(), user=self.admin)

    def collect_debts(self, day):
        for order_id in list(self.owing):
            if self.rng.random() > 0.04:
                continue
            with at(self.moment(day, 10, 18)):
                self.take_payment(Order.objects.get(pk=order_id))
            self.owing.remove(order_id)

    # ---------------------------------------------------------------- run
    def run(self):
        with at(self.moment(0, 8, 9)):
            for key, (name, phone) in SUPPLIERS.items():
                self.suppliers[key] = Supplier.objects.create(name=name, phone=phone)
            for code, name, cost, price, threshold, _ in PRODUCTS:
                self.products[code] = Product.objects.create(
                    code=code, name=name, sell_price=D(price), low_stock_threshold=threshold
                )
                self.cost[code] = cost
        self.restock(0, force=True)

        # A purchase entered by mistake and cancelled before use (R7 allows it).
        wrong = self.buy("electric", [("BL-7", 10)], 3)
        with at(self.moment(3, 12, 13)):
            warehouse.cancel_purchase(wrong.pk)
        if wrong.pk in self.unpaid:
            self.unpaid.remove(wrong.pk)

        for day in range(1, DAYS):
            weekday = (timezone.localdate() - timedelta(days=DAYS - day)).weekday()
            if weekday == 6:  # Sunday: closed
                continue
            if weekday == 0:
                self.restock(day)
            if weekday == 4:
                self.pay_debts(day)
            self.collect_debts(day)
            busy = 1 + (day > 45) + (day > 120)
            for _ in range(self.rng.randint(busy - 1, busy + 1)):
                # Orders from the last two working days are still in the garage.
                self.make_order(day, finish=day < DAYS - 2)

            if day in (45, 110, 160):
                code, note = {
                    45: ("BL-7", "Qutuda sınıq gəldi"),
                    110: ("AC-50", "Qab sızdırır"),
                    160: ("WB-60", "Anbarda zədələnib"),
                }[day]
                if self.stock(code) >= 1:
                    with at(self.moment(day, 17, 18)):
                        warehouse.write_off(self.products[code].pk, 1, note=note)
