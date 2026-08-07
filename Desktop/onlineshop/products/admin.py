from django.contrib import admin
from .models import Brand, Category, Sneaker, Order, OrderItem

admin.site.register(Brand)
admin.site.register(Category)

class OrderItemInline(admin.TabularInline):
    model = OrderItem
    raw_id_fields = ['sneaker']
    extra = 0

@admin.action(description='Підтвердити оплату вибраних замовлень')
def make_paid(modeladmin, request, queryset):
    queryset.update(paid=True, status='paid')

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ['id', 'first_name', 'last_name', 'phone', 'status', 'paid', 'created_at']
    list_filter = ['paid', 'status', 'created_at']
    inlines = [OrderItemInline]
    actions = [make_paid]