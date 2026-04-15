from django.contrib import admin
from django.utils.html import format_html
import os
from django.conf import settings
from .models import Product, CartItem, Order, OrderItem

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'price', 'image_tag')
    list_display_links = ('name',)
    readonly_fields = ('image_tag',)
    search_fields = ('name',)
    actions = ['delete_selected_products']  # <-- жаңа әрекет

    def image_tag(self, obj):
        if obj.image:
            return format_html('<img src="{}" width="50" style="object-fit:cover;" />', obj.image.url)
        return "-"
    image_tag.short_description = 'Изображение'

    # Жаппай жою
    def delete_selected_products(self, request, queryset):
        count = queryset.count()
        for product in queryset:
            # Суретті серверден өшіру
            if product.image and os.path.isfile(product.image.path):
                os.remove(product.image.path)
        queryset.delete()
        self.message_user(request, f"{count} өнім(s) жойылды.")
    delete_selected_products.short_description = "Выделенные продукты удалить"

# CartItem админі
admin.site.register(CartItem)

class OrderItemInline(admin.TabularInline):
    model = OrderItem
    readonly_fields = ('product', 'quantity', 'price')
    extra = 0

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'total_price', 'status', 'created_at')
    list_filter = ('status', 'created_at')
    inlines = [OrderItemInline]
    actions = ['mark_as_accepted', 'mark_as_rejected']

    def mark_as_accepted(self, request, queryset):
        queryset.update(status='accepted')
    mark_as_accepted.short_description = "Принять выбранные заказы"

    def mark_as_rejected(self, request, queryset):
        queryset.update(status='rejected')
    mark_as_rejected.short_description = "Отклонить выбранные заказы"