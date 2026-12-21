from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.permissions import IsAdmin
from orders.models import Order

from . import rules, services
from .models import CustomerPayment
from .serializers import AddPaymentSerializer, PaymentSerializer


def balance_json(order):
    total, paid, debt, st = services.order_balance(order)
    return {
        "order": order.pk,
        "total": str(total),
        "paid": str(paid),
        "debt": str(debt),
        "status": st,
        "status_label": rules.STATUS_LABELS[st],
    }


class OrderPaymentsView(APIView):
    """GET: payments + balance of one order. POST: take a payment (US-11, R9)."""

    permission_classes = [IsAdmin]

    def _response(self, pk, http_status=status.HTTP_200_OK):
        order = get_object_or_404(
            Order.objects.prefetch_related("services", "products", "payments"), pk=pk
        )
        payments = CustomerPayment.objects.filter(order=order).select_related("created_by")
        data = balance_json(order)
        data["payments"] = PaymentSerializer(payments, many=True).data
        return Response(data, status=http_status)

    def get(self, request, pk):
        return self._response(pk)

    def post(self, request, pk):
        get_object_or_404(Order, pk=pk)
        data = AddPaymentSerializer(data=request.data)
        data.is_valid(raise_exception=True)
        services.add_payment(pk, user=request.user, **data.validated_data)
        return self._response(pk, status.HTTP_201_CREATED)


class DebtsView(APIView):
    """US-12. Who owes money: every completed order that is not fully paid."""

    permission_classes = [IsAdmin]

    def get(self, request):
        rows = services.debtor_orders()
        items = [
            {
                "order": order.pk,
                "customer": order.customer_id,
                "customer_name": order.customer.full_name,
                "customer_phone": order.customer.phone,
                "plate": order.plate,
                "completed_at": order.completed_at,
                "total": str(total),
                "paid": str(paid),
                "debt": str(debt),
                "status": st,
                "status_label": rules.STATUS_LABELS[st],
            }
            for order, total, paid, debt, st in rows
        ]
        total_debt = sum((r[3] for r in rows), services.ZERO)
        return Response({"total_debt": str(total_debt), "count": len(items), "orders": items})
