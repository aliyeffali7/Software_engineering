from rest_framework import serializers

from .models import User


class UserSerializer(serializers.ModelSerializer):
    full_name = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = ["id", "email", "first_name", "last_name", "full_name", "role", "phone"]
        read_only_fields = ["id", "role"]

    def get_full_name(self, obj):
        return obj.get_full_name() or obj.email


class MechanicCreateSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)

    class Meta:
        model = User
        fields = ["id", "email", "first_name", "last_name", "phone", "password"]

    def create(self, validated_data):
        return User.objects.create_user(role=User.Role.MECHANIC, **validated_data)
