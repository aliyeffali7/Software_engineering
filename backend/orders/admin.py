from django.contrib import admin

from .models import Order, OrderProduct, OrderService

admin.site.register([Order, OrderService, OrderProduct])
