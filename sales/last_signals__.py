from django.db.models.signals import post_save, pre_save
from django.dispatch import receiver
from .models import ProductVariant, ProductVariantAttributeValue
from .utils import random_code


@receiver(post_save, sender=ProductVariant)
def generate_variant_sku_and_name(sender, instance, created, **kwargs):

    # مرحله اول - فقط هنگام ایجاد اولیه SKU بسازیم اگر خالی بود
    if created and not instance.sku:

        base = instance.product.name.replace(" ", "").upper()[:10]
        instance.sku = f"{base}-{random_code()}"
        instance.save(update_fields=["sku"])

    # مرحله دوم - ساخت نام Variant و SKU دقیق‌تر پس از وجود attributes
    attrs = instance.attributes.select_related("value__attribute")
    # print('attrs', attrs)
    # print( "instance.attribiutes : ",instance.attributes)
    if not attrs.exists():
        return

    # تولید نام خوانا برای Variant
    parts = []
    for a in attrs:
        parts.append(f"{a.value.attribute.name}: {a.value.value}")

    instance.variant_name = " | ".join(parts)

    # تولید SKU نهایی
    sku_code = "-".join(
        a.value.value.replace(" ", "").upper() for a in attrs
    )

    # new_sku = f"{instance.product.name.replace(' ','').upper()}-{sku_code}-{random_code()}"
    new_sku = f"{instance.product.name.replace(' ','').upper()}-{sku_code}"
    print(new_sku)
    if instance.sku != new_sku:
        print("in ----->")
        instance.sku = new_sku
        instance.save(update_fields=["sku"]) #

