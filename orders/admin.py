from django.contrib import admin

from .models import Order, OrderItem


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ['name', 'price', 'quantity']


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ['reference', 'customer_name', 'phone', 'total', 'status', 'created_at']
    list_filter = ['status', 'created_at']
    search_fields = ['reference', 'customer_name', 'phone']
    inlines = [OrderItemInline]
