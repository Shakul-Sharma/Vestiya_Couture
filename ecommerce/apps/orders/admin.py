from django.contrib import admin
from .models import Order, OrderItem


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ('product', 'variant', 'product_name', 'variant_info', 'price', 'quantity', 'get_total')
    fields = ('product_name', 'variant_info', 'price', 'quantity', 'get_total')

    def get_total(self, obj):
        return f"₹{obj.get_total()}"
    get_total.short_description = 'Total'


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('order_number', 'user', 'shipping_name', 'total', 'status', 'payment_status', 'payment_method', 'created_at')
    list_filter = ('status', 'payment_status', 'payment_method', 'created_at')
    list_editable = ('status', 'payment_status')
    search_fields = ('order_number', 'user__email', 'shipping_name', 'shipping_phone')
    readonly_fields = ('order_number', 'user', 'subtotal', 'total', 'created_at', 'updated_at')
    inlines = [OrderItemInline]
    fieldsets = (
        ('Order Info', {'fields': ('order_number', 'user', 'status', 'notes', 'tracking_number')}),
        ('Shipping Address', {'fields': ('shipping_name', 'shipping_phone', 'shipping_address_line1', 'shipping_address_line2', 'shipping_city', 'shipping_state', 'shipping_pincode')}),
        ('Payment', {'fields': ('payment_method', 'payment_status', 'payment_id')}),
        ('Amounts', {'fields': ('subtotal', 'shipping_cost', 'discount', 'total')}),
        ('Timestamps', {'fields': ('created_at', 'updated_at'), 'classes': ('collapse',)}),
    )
