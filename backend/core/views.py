from django.db import connection
from django.http import JsonResponse
from django.utils import timezone
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

from accounts.permissions import IsAdmin
from orders.models import Order
from orders.services import revenue_and_profit
from payments import services as payments
from warehouse import services as warehouse
from warehouse.serializers import ProductSerializer


@api_view(["GET"])
@permission_classes([AllowAny])
def health(request):
    """Liveness + database check, used by Docker healthcheck and CI."""
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
        db = "ok"
    except Exception:  # noqa: BLE001 - any DB error means "not healthy"
        db = "error"
    code = 200 if db == "ok" else 503
    return JsonResponse({"status": "ok" if db == "ok" else "error", "database": db}, status=code)


@api_view(["GET"])
@permission_classes([IsAdmin])
def dashboard(request):
    now = timezone.localtime()
    month_start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    revenue, profit = revenue_and_profit(month_start)
    return Response(
        {
            "open_orders": Order.objects.filter(status=Order.Status.OPEN).count(),
            "month_revenue": str(revenue),
            "month_profit": str(profit),
            "stock_value": str(warehouse.stock_value()),
            "supplier_debt": str(warehouse.total_supplier_debt()),
            "customer_debt": str(payments.total_customer_debt()),
            "month_collected": str(payments.collected_since(month_start)),
            "low_stock": ProductSerializer(warehouse.low_stock_products(), many=True).data,
        }
    )
