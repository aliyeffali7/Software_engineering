from rest_framework import serializers

from .models import Customer


class CustomerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Customer
        fields = [
            "id",
            "full_name",
            "phone",
            "car_brand",
            "car_model",
            "plate",
            "note",
            "created_at",
        ]
        read_only_fields = ["id", "created_at"]

    def validate_plate(self, value):
        return value.replace(" ", "").upper()
