from rest_framework import serializers

from .models import CustomerPayment


class PaymentSerializer(serializers.ModelSerializer):
    method_label = serializers.CharField(source="get_method_display", read_only=True)
    created_by_name = serializers.SerializerMethodField()

    class Meta:
        model = CustomerPayment
        fields = [
            "id",
            "order",
            "amount",
            "method",
            "method_label",
            "note",
            "created_at",
            "created_by_name",
        ]
        read_only_fields = ["order"]

    def get_created_by_name(self, obj):
        return str(obj.created_by) if obj.created_by else None


class AddPaymentSerializer(serializers.Serializer):
    amount = serializers.DecimalField(max_digits=12, decimal_places=2)
    method = serializers.ChoiceField(
        choices=CustomerPayment.Method.choices, default=CustomerPayment.Method.CASH
    )
    note = serializers.CharField(max_length=200, required=False, allow_blank=True, default="")
