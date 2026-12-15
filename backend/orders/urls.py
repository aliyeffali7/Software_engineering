from django.urls import path

from . import views

urlpatterns = [
    path("", views.OrderListCreateView.as_view(), name="orders"),
    path("<int:pk>/", views.OrderDetailView.as_view(), name="order-detail"),
    path("<int:pk>/services/", views.OrderServicesView.as_view(), name="order-services"),
    path(
        "<int:pk>/services/<int:line_id>/",
        views.OrderServiceDeleteView.as_view(),
        name="order-service-delete",
    ),
    path("<int:pk>/products/", views.OrderProductsView.as_view(), name="order-products"),
    path(
        "<int:pk>/products/<int:line_id>/",
        views.OrderProductDeleteView.as_view(),
        name="order-product-delete",
    ),
    path("<int:pk>/discount/", views.OrderDiscountView.as_view(), name="order-discount"),
    path("<int:pk>/complete/", views.OrderCompleteView.as_view(), name="order-complete"),
    path("<int:pk>/reopen/", views.OrderReopenView.as_view(), name="order-reopen"),
    path("<int:pk>/cancel/", views.OrderCancelView.as_view(), name="order-cancel"),
]
