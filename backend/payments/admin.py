from django.contrib import admin

from .models import CustomerPayment


@admin.register(CustomerPayment)
class CustomerPaymentAdmin(admin.ModelAdmin):
    list_display = ["id", "order", "amount", "method", "created_at"]
    list_filter = ["method"]
