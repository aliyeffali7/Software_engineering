from django.db.models import Q
from django.http import Http404
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.permissions import IsAdmin

from . import rules, services
from .models import Order
from .serializers import (
    AddProductSerializer,
    AddServiceSerializer,
    DiscountSerializer,
    OrderCreateSerializer,
    OrderListSerializer,
    OrderSerializer,
    OrderUpdateSerializer,
)

PAGE_SIZE = 50


def page_param(request):
    raw = request.query_params.get("page", "1")
    return max(1, int(raw)) if raw.isdecimal() else 1


def visible_orders(user):
    """R8. A mechanic's queryset holds only orders assigned to them."""
    qs = Order.objects.select_related("customer", "mechanic").prefetch_related(
        "services", "products__product", "payments"
    )
    return qs if user.is_admin else qs.filter(mechanic=user)


def get_order_for(user, pk):
    """R8. Another mechanic's order answers 404, so its existence is not leaked."""
    order = visible_orders(user).filter(pk=pk).first()
    if order is None or not rules.can_view_order(user.is_admin, user.pk, order.mechanic_id):
        raise Http404
    return order


def order_response(user, order_id, http_status=status.HTTP_200_OK):
    data = OrderSerializer(get_order_for(user, order_id)).data
    return Response(data if user.is_admin else rules.hide_costs(data), status=http_status)


class OrderListCreateView(APIView):
    """GET answers one page (?page=1, 50 orders); X-Total-Count holds the full count."""

    def get(self, request):
        qs = visible_orders(request.user)
        st = request.query_params.get("status")
        if st:
            qs = qs.filter(status=st)
        q = request.query_params.get("q", "").strip()
        if q:
            match = Q(plate__icontains=q) | Q(customer__full_name__icontains=q)
            if q.isdecimal():
                match |= Q(pk=int(q))
            qs = qs.filter(match)
        total = qs.count()
        # No page past the end, so a huge ?page= cannot overflow the SQL OFFSET.
        start = min((page_param(request) - 1) * PAGE_SIZE, total)
        page = qs.order_by("-created_at", "-pk")[start : start + PAGE_SIZE]
        data = OrderListSerializer(page, many=True).data
        return Response(
            data if request.user.is_admin else rules.hide_costs(data),
            headers={"X-Total-Count": str(total)},
        )

    def post(self, request):
        if not request.user.is_admin:
            return Response({"detail": "Sifarişi yalnız rəhbər açır."}, status=403)
        data = OrderCreateSerializer(data=request.data)
        data.is_valid(raise_exception=True)
        order = services.create_order(**data.validated_data)
        return order_response(request.user, order.pk, status.HTTP_201_CREATED)


class OrderDetailView(APIView):
    def get(self, request, pk):
        return order_response(request.user, pk)

    def patch(self, request, pk):
        if not request.user.is_admin:
            return Response({"detail": "Yalnız rəhbər dəyişə bilər."}, status=403)
        get_order_for(request.user, pk)
        data = OrderUpdateSerializer(data=request.data, partial=True)
        data.is_valid(raise_exception=True)
        services.update_order(pk, **data.validated_data)
        return order_response(request.user, pk)


class OrderServicesView(APIView):
    def post(self, request, pk):
        get_order_for(request.user, pk)
        data = AddServiceSerializer(data=request.data)
        data.is_valid(raise_exception=True)
        services.add_service(pk, **data.validated_data)
        return order_response(request.user, pk, status.HTTP_201_CREATED)


class OrderServiceDeleteView(APIView):
    def delete(self, request, pk, line_id):
        get_order_for(request.user, pk)
        services.remove_service(pk, line_id)
        return order_response(request.user, pk)


class OrderProductsView(APIView):
    def post(self, request, pk):
        get_order_for(request.user, pk)
        data = AddProductSerializer(data=request.data)
        data.is_valid(raise_exception=True)
        v = data.validated_data
        services.add_product(pk, v["product"].pk, v["quantity"], v.get("unit_price"))
        return order_response(request.user, pk, status.HTTP_201_CREATED)


class OrderProductDeleteView(APIView):
    def delete(self, request, pk, line_id):
        order = get_order_for(request.user, pk)
        if not order.products.filter(pk=line_id).exists():
            raise Http404
        services.remove_product(pk, line_id)
        return order_response(request.user, pk)


class OrderDiscountView(APIView):
    permission_classes = [IsAdmin]

    def post(self, request, pk):
        get_order_for(request.user, pk)
        data = DiscountSerializer(data=request.data)
        data.is_valid(raise_exception=True)
        services.set_discount(pk, data.validated_data["discount"])
        return order_response(request.user, pk)


class OrderCompleteView(APIView):
    permission_classes = [IsAdmin]

    def post(self, request, pk):
        get_order_for(request.user, pk)
        services.complete(pk)
        return order_response(request.user, pk)


class OrderReopenView(APIView):
    def post(self, request, pk):
        get_order_for(request.user, pk)
        services.reopen(pk, request.user)
        return order_response(request.user, pk)


class OrderCancelView(APIView):
    permission_classes = [IsAdmin]

    def post(self, request, pk):
        get_order_for(request.user, pk)
        services.cancel(pk)
        return order_response(request.user, pk)
