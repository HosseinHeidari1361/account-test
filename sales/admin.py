from django.contrib import admin
from .models import (
    Unit, Category, Brands, Product,
    ProductAttribute, ProductAttributeValue,
    ProductVariant, ProductVariantAttributeValue,
    Order, OrderItem,
    Shipment, ShipmentItem
)

# Register your models here.
# ---------------------------
#  Inlines
# ---------------------------

class ProductVariantInline(admin.TabularInline):
    model = ProductVariant
    extra = 1


class ProductVariantAttributeValueInline(admin.TabularInline):
    model = ProductVariantAttributeValue
    extra = 1


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 1


# ---------------------------
#  Admin Models
# ---------------------------
@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    list_display = ('product', 'quantity', 'unit_price')
@admin.register(Unit)
class UnitAdmin(admin.ModelAdmin):
    list_display = ("name", "company", "symbol")


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "company")


@admin.register(Brands)
class BrandsAdmin(admin.ModelAdmin):
    list_display = ("name", "company")


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ("name", "company", "unit", "brand", "category")
    list_filter = ("company", "brand", "category")
    search_fields = ("name",)
    inlines = [ProductVariantInline]


@admin.register(ProductVariant)
class ProductVariantAdmin(admin.ModelAdmin):
    list_display = ("product", "sku", "price", "stock")
    search_fields = ("sku",)
    inlines = [ProductVariantAttributeValueInline]


@admin.register(ProductAttribute)
class ProductAttributeAdmin(admin.ModelAdmin):
    list_display = ("name", "company")


@admin.register(ProductAttributeValue)
class ProductAttributeValueAdmin(admin.ModelAdmin):
    list_display = ("attribute", "value")


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("id", "company", "customer", "user", "created_at")
    inlines = [OrderItemInline]


@admin.register(Shipment)
class ShipmentAdmin(admin.ModelAdmin):
    pass


@admin.register(ShipmentItem)
class ShipmentItemAdmin(admin.ModelAdmin):
    pass
