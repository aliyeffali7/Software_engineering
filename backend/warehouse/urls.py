from django.urls import path

from . import views

urlpatterns = [
    path("suppliers/", views.SupplierListCreateView.as_view(), name="suppliers"),
    path("products/", views.ProductListCreateView.as_view(), name="products"),
    path("products/<int:pk>/", views.ProductDetailView.as_view(), name="product-detail"),
    path("products/<int:pk>/batches/", views.ProductBatchesView.as_view(), name="product-batches"),
    path(
        "products/<int:pk>/write-off/",
        views.ProductWriteOffView.as_view(),
        name="product-write-off",
    ),
    path("movements/", views.MovementListView.as_view(), name="movements"),
    path("purchases/", views.PurchaseListCreateView.as_view(), name="purchases"),
    path("purchases/<int:pk>/pay/", views.PurchasePayView.as_view(), name="purchase-pay"),
    path("purchases/<int:pk>/cancel/", views.PurchaseCancelView.as_view(), name="purchase-cancel"),
]
