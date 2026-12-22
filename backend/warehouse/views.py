"""Views only read the request, call a service and return the result."""

from django.db.models import DecimalField, ExpressionWrapper, F, Q, Sum, Value
from django.db.models.functions import Coalesce
from django.shortcuts import get_object_or_404
from rest_framework import generics, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.permissions import IsAdmin

from . import services
from .models import Product, Purchase, StockMovement, Supplier
from .serializers import (
    AmountSerializer,
    BatchSerializer,
    MovementSerializer,
    ProductSerializer,
    PurchaseCreateSerializer,
    PurchaseSerializer,
    SupplierSerializer,
    WriteOffSerializer,
)

MONEY = DecimalField(max_digits=14, decimal_places=2)


class SupplierListCreateView(generics.ListCreateAPIView):
    permission_classes = [IsAdmin]
    serializer_class = SupplierSerializer

    def get_queryset(self):
        active = Q(purchases__status=Purchase.Status.ACTIVE)
        return Supplier.objects.annotate(
            debt=ExpressionWrapper(
                Coalesce(Sum("purchases__total", filter=active), Value(0, output_field=MONEY))
                - Coalesce(
                    Sum("purchases__paid_amount", filter=active), Value(0, output_field=MONEY)
                ),
                output_field=MONEY,
            )
        )


class ProductListCreateView(generics.ListCreateAPIView):
    """US-1. Everyone can read (mechanics pick parts for orders), only admin creates."""

    serializer_class = ProductSerializer

    def get_permissions(self):
        return [IsAdmin()] if self.request.method == "POST" else [IsAuthenticated()]

    def get_queryset(self):
        qs = Product.objects.all()
        q = self.request.query_params.get("q", "").strip()
        if q:
            qs = qs.filter(Q(name__icontains=q) | Q(code__icontains=q))
        if self.request.query_params.get("low") == "1":
            qs = qs.filter(stock_quantity__lte=F("low_stock_threshold"))
        return qs

    def create(self, request, *args, **kwargs):
        code = request.data.get("code", "")
        if code and Product.objects.filter(code=code).exists():
            return Response(
                {"detail": "Bu kodla məhsul artıq var."}, status=status.HTTP_409_CONFLICT
            )
        return super().create(request, *args, **kwargs)


class ProductDetailView(generics.RetrieveUpdateAPIView):
    permission_classes = [IsAdmin]
    serializer_class = ProductSerializer
    queryset = Product.objects.all()

    def update(self, request, *args, **kwargs):
        code = request.data.get("code", "")
        if code and Product.objects.filter(code=code).exclude(pk=kwargs["pk"]).exists():
            return Response(
                {"detail": "Bu kodla məhsul artıq var."}, status=status.HTTP_409_CONFLICT
            )
        return super().update(request, *args, **kwargs)


class ProductBatchesView(APIView):
    permission_classes = [IsAdmin]

    def get(self, request, pk):
        product = get_object_or_404(Product, pk=pk)
        batches = product.batches.select_related("purchase_line").order_by("received_at", "id")
        return Response(BatchSerializer(batches, many=True).data)


class ProductWriteOffView(APIView):
    permission_classes = [IsAdmin]

    def post(self, request, pk):
        data = WriteOffSerializer(data=request.data)
        data.is_valid(raise_exception=True)
        cost = services.write_off(pk, data.validated_data["quantity"], data.validated_data["note"])
        return Response({"cost": str(cost)}, status=status.HTTP_201_CREATED)


class MovementListView(generics.ListAPIView):
    permission_classes = [IsAdmin]
    serializer_class = MovementSerializer

    def get_queryset(self):
        qs = StockMovement.objects.select_related("product")
        product = self.request.query_params.get("product")
        if product:
            qs = qs.filter(product_id=product) if product.isdecimal() else qs.none()
        return qs[:200]


class PurchaseListCreateView(APIView):
    permission_classes = [IsAdmin]

    def get(self, request):
        qs = Purchase.objects.select_related("supplier").prefetch_related(
            "lines__product", "payments"
        )
        return Response(PurchaseSerializer(qs, many=True).data)

    def post(self, request):
        data = PurchaseCreateSerializer(data=request.data)
        data.is_valid(raise_exception=True)
        v = data.validated_data
        purchase = services.create_purchase(
            v["supplier"],
            [(line["product"], line["quantity"], line["unit_cost"]) for line in v["lines"]],
            paid_amount=v["paid_amount"],
            user=request.user,
            invoice_no=v["invoice_no"],
        )
        return Response(PurchaseSerializer(purchase).data, status=status.HTTP_201_CREATED)


class PurchasePayView(APIView):
    permission_classes = [IsAdmin]

    def post(self, request, pk):
        get_object_or_404(Purchase, pk=pk)
        data = AmountSerializer(data=request.data)
        data.is_valid(raise_exception=True)
        purchase = services.pay_supplier(pk, data.validated_data["amount"])
        return Response(PurchaseSerializer(purchase).data)


class PurchaseCancelView(APIView):
    permission_classes = [IsAdmin]

    def post(self, request, pk):
        get_object_or_404(Purchase, pk=pk)
        purchase = services.cancel_purchase(pk)
        return Response(PurchaseSerializer(purchase).data)
