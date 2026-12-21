from django.urls import path

from . import views

urlpatterns = [
    path("monthly/", views.MonthlyReportView.as_view(), name="report-monthly"),
    path("top-products/", views.TopProductsReportView.as_view(), name="report-top-products"),
    path("mechanics/", views.MechanicsReportView.as_view(), name="report-mechanics"),
]
