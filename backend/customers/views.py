from django.db.models import Q
from rest_framework import generics, status
from rest_framework.response import Response

from accounts.permissions import IsAdmin

from .models import Customer
from .serializers import CustomerSerializer


class CustomerListCreateView(generics.ListCreateAPIView):
    """US-4. Search by name, phone or plate with ?q=."""

    permission_classes = [IsAdmin]
    serializer_class = CustomerSerializer

    def get_queryset(self):
        qs = Customer.objects.all()
        q = self.request.query_params.get("q", "").strip()
        if q:
            qs = qs.filter(
                Q(full_name__icontains=q) | Q(phone__icontains=q) | Q(plate__icontains=q)
            )
        return qs

    def create(self, request, *args, **kwargs):
        phone = request.data.get("phone", "")
        if phone and Customer.objects.filter(phone=phone).exists():
            return Response(
                {"detail": "Bu telefon nömrəsi ilə müştəri artıq var."},
                status=status.HTTP_409_CONFLICT,
            )
        return super().create(request, *args, **kwargs)


class CustomerDetailView(generics.RetrieveUpdateAPIView):
    permission_classes = [IsAdmin]
    serializer_class = CustomerSerializer
    queryset = Customer.objects.all()

    def update(self, request, *args, **kwargs):
        phone = request.data.get("phone", "")
        if phone and Customer.objects.filter(phone=phone).exclude(pk=kwargs["pk"]).exists():
            return Response(
                {"detail": "Bu telefon nömrəsi ilə müştəri artıq var."},
                status=status.HTTP_409_CONFLICT,
            )
        return super().update(request, *args, **kwargs)
