from django.contrib import admin

from .models import Product, ProductBatch, Purchase, StockMovement, Supplier

admin.site.register([Supplier, Product, ProductBatch, Purchase, StockMovement])
