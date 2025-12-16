# signals.py
from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver
from decimal import Decimal
from .models import ProductVariant, ProductVariantAttributeValue
import random, string

def random_code(n=4):
    return ''.join(random.choices(string.ascii_uppercase + string.digits, k=n))

def build_variant_attributes_list(variant):
    """
    برمی‌گرداند: [
      {"attribute": "Color", "value": "Red"},
      ...
    ]
    """
    attrs_qs = variant.attributes.select_related("value__attribute").all()
    return [
        {"attribute": a.value.attribute.name, "value": a.value.value}
        for a in attrs_qs
    ]

def build_variant_snapshot(variant):
    """
    snapshot کامل مشابه چیزی که در مدل قبلا طراحی شده بود
    """
    product = variant.product
    brand = getattr(product, "brand", None)
    category = getattr(product, "category", None)
    unit = getattr(product, "unit", None)

    attributes_data = build_variant_attributes_list(variant)

    return {
        "product": {
            "id": product.id,
            "name": product.name,
            "description": product.description,
        },
        "brand": {
            "id": brand.id if brand else None,
            "name": brand.name if brand else None,
        },
        "category": {
            "id": category.id if category else None,
            "name": category.name if category else None,
        },
        "unit": {
            "id": unit.id if unit else None,
            "name": unit.name if unit else None,
            "symbol": getattr(unit, "symbol", None),
        },
        "variant": {
            "id": variant.id,
            "sku": variant.sku,
            "price": float(variant.price) if variant.price is not None else None,
            "stock": float(variant.stock) if variant.stock is not None else None,
            "attributes": attributes_data,
        }
    }

def build_sku_for_variant(variant):
    """
    تولید SKU: PRODUCTNAME-ATTR1-ATTR2-RAND
    اگر هیچ attribute نداشت، فقط PRODUCTNAME-RAND
    """
    base = variant.product.name.replace(" ", "").upper()[:30]  # محافظت از طول زیاد
    attrs = variant.attributes.select_related("value__attribute").all()

    if attrs:
        parts = [a.value.value.replace(" ", "").upper() for a in attrs]
        sku_core = "-".join(parts)
        sku = f"{base}-{sku_core}-{random_code()}"
    else:
        sku = f"{base}-{random_code()}"
    return sku

# --------------------
# post_save for ProductVariant: create SKU if empty, build snapshot
# --------------------
@receiver(post_save, sender=ProductVariant)
def product_variant_post_save(sender, instance: ProductVariant, created, **kwargs):
    # 1) اگر ایجاد شده و sku خالی است، یک sku اولیه بساز (update_fields)
    changed = False
    if created and not instance.sku:
        new_sku = build_sku_for_variant(instance)
        # تضمین یکتایی نهایی — در حالی که collision خیلی بعید است، اما ایمن باشیم
        # در صورت تکرار یکبار دوباره تولید می‌کنیم
        if ProductVariant.objects.filter(sku=new_sku).exists():
            new_sku = build_sku_for_variant(instance)
        instance.sku = new_sku
        instance.save(update_fields=["sku"])
        changed = True

    # 2) snapshot را هر بار بروزرسانی کن (ممکن است قیمت/stock تغییر کند)
    new_snapshot = build_variant_snapshot(instance)
    if instance.snapshot != new_snapshot:
        instance.snapshot = new_snapshot
        # اگر قبلاً created بود، ممکن است recursion رخ دهد - اما update_fields مانع loop می‌شود
        instance.save(update_fields=["snapshot"])

# --------------------
# post_save & post_delete for ProductVariantAttributeValue
# هر بار که attribute برای variant اضافه/حذف شد، sku و snapshot بروزرسانی شوند
# --------------------
@receiver(post_save, sender=ProductVariantAttributeValue)
def variant_attribute_value_saved(sender, instance: ProductVariantAttributeValue, created, **kwargs):
    variant = instance.variant
    # regenerate sku and snapshot
    new_sku = build_sku_for_variant(variant)
    if new_sku != variant.sku:
        variant.sku = new_sku
    new_snapshot = build_variant_snapshot(variant)
    if new_snapshot != variant.snapshot:
        variant.snapshot = new_snapshot
    variant.save(update_fields=["sku", "snapshot"])

@receiver(post_delete, sender=ProductVariantAttributeValue)
def variant_attribute_value_deleted(sender, instance: ProductVariantAttributeValue, **kwargs):
    variant = instance.variant
    new_sku = build_sku_for_variant(variant)
    if new_sku != variant.sku:
        variant.sku = new_sku
    new_snapshot = build_variant_snapshot(variant)
    if new_snapshot != variant.snapshot:
        variant.snapshot = new_snapshot
    variant.save(update_fields=["sku", "snapshot"])
