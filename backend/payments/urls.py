from django.urls import path

from . import views

urlpatterns = [
    path("orders/<int:pk>/", views.OrderPaymentsView.as_view(), name="order-payments"),
    path("debts/", views.DebtsView.as_view(), name="debts"),
]
