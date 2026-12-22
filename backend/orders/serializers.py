from decimal import Decimal

from rest_framework import serializers

from accounts.models import User
from customers.models import Customer
from payments import rules as payment_rules
from warehouse.models import Product

from .models import Order, OrderProduct, OrderService
from .services import totals


class OrderServiceSerializer(serializers.ModelSerializer):
    class Meta:
        model = OrderService
        fields = ["id", "name", "price"]


class OrderProductSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source="product.name", read_only=True)
    product_code = serializers.CharField(source="product.code", read_only=True)
    line_total = serializers.DecimalField(max_digits=12, decimal_places=2, read_only=True)

    class Meta:
        model = OrderProduct
        fields = [
            "id",
            "product",
            "product_name",
            "product_code",
            "quantity",
            "unit_price",
            "line_total",
            "cost_total",
        ]


class OrderSerializer(serializers.ModelSerializer):
    customer_name = serializers.CharField(source="customer.full_name", read_only=True)
    customer_phone = serializers.CharField(source="customer.phone", read_only=True)
    mechanic_name = serializers.SerializerMethodField()
    status_label = serializers.CharField(source="get_status_display", read_only=True)
    services = OrderServiceSerializer(many=True, read_only=True)
    products = OrderProductSerializer(many=True, read_only=True)
    totals = serializers.SerializerMethodField()
    payment = serializers.SerializerMethodField()

    class Meta:
        model = Order
        fields = [
            "id",
            "customer",
            "customer_name",
            "customer_phone",
            "mechanic",
            "mechanic_name",
            "car_brand",
            "car_model",
            "plate",
            "complaint",
            "status",
            "status_label",
            "discount",
            "created_at",
            "completed_at",
            "services",
            "products",
            "totals",
            "payment",
        ]

    def get_mechanic_name(self, obj):
        return str(obj.mechanic) if obj.mechanic else None

    def get_payment(self, obj):
        """R9. Only a completed order has a balance; open and cancelled ones owe nothing."""
        if obj.status != Order.Status.COMPLETED:
            return None
        total = totals(obj).total
        paid = sum((p.amount for p in obj.payments.all()), Decimal("0"))
        status = payment_rules.payment_status(total, paid)
        return {
            "paid": str(paid),
            "debt": str(payment_rules.order_debt(total, paid)),
            "status": status,
            "status_label": payment_rules.STATUS_LABELS[status],
        }

    def get_totals(self, obj):
        t = totals(obj)
        return {k: str(v) for k, v in t.__dict__.items()}


class OrderListSerializer(OrderSerializer):
    class Meta(OrderSerializer.Meta):
        fields = [f for f in OrderSerializer.Meta.fields if f not in ("services", "products")]


class OrderCreateSerializer(serializers.Serializer):
    customer = serializers.PrimaryKeyRelatedField(queryset=Customer.objects.all())
    mechanic = serializers.PrimaryKeyRelatedField(
        queryset=User.objects.filter(role=User.Role.MECHANIC), required=False, allow_null=True
    )
    complaint = serializers.CharField(max_length=500, required=False, allow_blank=True, default="")


class OrderUpdateSerializer(serializers.Serializer):
    mechanic = serializers.PrimaryKeyRelatedField(
        queryset=User.objects.filter(role=User.Role.MECHANIC), required=False, allow_null=True
    )
    complaint = serializers.CharField(max_length=500, required=False, allow_blank=True)


class AddServiceSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=200)
    price = serializers.DecimalField(max_digits=12, decimal_places=2)


class AddProductSerializer(serializers.Serializer):
    product = serializers.PrimaryKeyRelatedField(queryset=Product.objects.all())
    quantity = serializers.IntegerField(min_value=1)
    unit_price = serializers.DecimalField(
        max_digits=12, decimal_places=2, min_value=0, required=False, allow_null=True
    )


class DiscountSerializer(serializers.Serializer):
    discount = serializers.DecimalField(max_digits=12, decimal_places=2)
