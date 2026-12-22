from rest_framework import serializers

from .models import Product, ProductBatch, Purchase, StockMovement, Supplier, SupplierPayment
from .rules import is_low_stock


class SupplierSerializer(serializers.ModelSerializer):
    debt = serializers.DecimalField(max_digits=12, decimal_places=2, read_only=True)

    class Meta:
        model = Supplier
        fields = ["id", "name", "phone", "debt"]


class ProductSerializer(serializers.ModelSerializer):
    """No purchase cost here: mechanics also read this list (R8)."""

    is_low_stock = serializers.SerializerMethodField()

    class Meta:
        model = Product
        fields = [
            "id",
            "name",
            "code",
            "unit",
            "sell_price",
            "stock_quantity",
            "low_stock_threshold",
            "is_low_stock",
        ]
        read_only_fields = ["id", "stock_quantity", "is_low_stock"]

    def update(self, instance, validated_data):
        """Write only the edited columns: a full save() would put a stale
        stock_quantity back if an order took parts at the same moment (R1)."""
        for field, value in validated_data.items():
            setattr(instance, field, value)
        instance.save(update_fields=list(validated_data))
        instance.refresh_from_db()
        return instance

    def get_is_low_stock(self, obj):
        return is_low_stock(obj.stock_quantity, obj.low_stock_threshold)


class BatchSerializer(serializers.ModelSerializer):
    purchase_id = serializers.IntegerField(source="purchase_line.purchase_id", default=None)

    class Meta:
        model = ProductBatch
        fields = ["id", "unit_cost", "quantity", "remaining_quantity", "received_at", "purchase_id"]


class MovementSerializer(serializers.ModelSerializer):
    kind_label = serializers.CharField(source="get_kind_display")
    product_name = serializers.CharField(source="product.name")

    class Meta:
        model = StockMovement
        fields = [
            "id",
            "product",
            "product_name",
            "batch",
            "kind",
            "kind_label",
            "quantity",
            "unit_cost",
            "order_product_id",
            "note",
            "created_at",
        ]


class PurchaseLineInputSerializer(serializers.Serializer):
    product = serializers.PrimaryKeyRelatedField(queryset=Product.objects.all())
    quantity = serializers.IntegerField(min_value=1)
    unit_cost = serializers.DecimalField(max_digits=12, decimal_places=2, min_value=0)


class PurchaseCreateSerializer(serializers.Serializer):
    supplier = serializers.PrimaryKeyRelatedField(queryset=Supplier.objects.all())
    invoice_no = serializers.CharField(max_length=60, required=False, allow_blank=True, default="")
    paid_amount = serializers.DecimalField(max_digits=12, decimal_places=2, default=0)
    lines = PurchaseLineInputSerializer(many=True)


class PaymentSerializer(serializers.ModelSerializer):
    class Meta:
        model = SupplierPayment
        fields = ["id", "amount", "created_at"]


class PurchaseSerializer(serializers.ModelSerializer):
    supplier_name = serializers.CharField(source="supplier.name", read_only=True)
    debt = serializers.SerializerMethodField()
    lines = serializers.SerializerMethodField()
    payments = PaymentSerializer(many=True, read_only=True)

    class Meta:
        model = Purchase
        fields = [
            "id",
            "supplier",
            "supplier_name",
            "invoice_no",
            "total",
            "paid_amount",
            "debt",
            "status",
            "created_at",
            "lines",
            "payments",
        ]

    def get_debt(self, obj):
        return str(obj.debt) if obj.status == Purchase.Status.ACTIVE else "0.00"

    def get_lines(self, obj):
        return [
            {
                "id": line.id,
                "product": line.product_id,
                "product_name": line.product.name,
                "quantity": line.quantity,
                "unit_cost": str(line.unit_cost),
                "line_total": str(line.line_total),
            }
            for line in obj.lines.all()
        ]


class AmountSerializer(serializers.Serializer):
    amount = serializers.DecimalField(max_digits=12, decimal_places=2)


class WriteOffSerializer(serializers.Serializer):
    quantity = serializers.IntegerField(min_value=1)
    note = serializers.CharField(max_length=300, required=False, allow_blank=True, default="")
