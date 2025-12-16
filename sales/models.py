import random
import string

from django.db import models
from django.db.models import JSONField

from core.models import *

#واحد های اندازه گیری
class Unit(BaseModel):
    company = models.ForeignKey(Company, on_delete=models.CASCADE)
    name = models.CharField(max_length=100)
    description = models.CharField(max_length=200)
    symbol = models.CharField(max_length=20)
    def __str__(self):
        return self.name
    class Meta:
        verbose_name_plural = 'واحد ها'
        verbose_name = 'واحد'
#دسته بندی محصولات
class Category(BaseModel):
    company = models.ForeignKey(Company, on_delete=models.CASCADE)
    name = models.CharField(max_length=100)
    description = models.CharField(max_length=200)
    def __str__(self):
        return self.name
    class Meta:
        verbose_name_plural = 'دسته بندی ها'
        verbose_name = 'دسته بندی'

class Brands(models.Model):
    company = models.ForeignKey(Company, on_delete=models.CASCADE)
    name = models.CharField(max_length=100)
    description = models.CharField(max_length=200)

    def __str__(self):
        return self.name
    class Meta:
        verbose_name_plural='برندها'
        verbose_name='برند'
#محصولات
class Product(BaseModel):
    company = models.ForeignKey(Company, on_delete=models.CASCADE)
    unit = models.ForeignKey(Unit, on_delete=models.CASCADE)
    brand = models.ForeignKey(Brands, on_delete=models.CASCADE, blank=True, null=True)
    category = models.ForeignKey(Category, on_delete=models.CASCADE)

    name = models.CharField(max_length=100)

    description = models.CharField(max_length=200)
    def __str__(self):
        return self.name
    class Meta:
        verbose_name_plural='محصولات'
        verbose_name='محصول'

#ویژگیهای کالاها
class ProductAttribute(BaseModel):  # مثلا رنگ، سایز، جنس
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name="product_attributes")
    name = models.CharField(max_length=100)  # Color / Size / Material
    def __str__(self):
        return self.name
    class Meta:
        verbose_name_plural='ویژگیهای محصولات'
        verbose_name='ویژگیهای محصولات'
#مقادیر ویژگیها
class ProductAttributeValue(BaseModel):  # قرمز، آبی، XL، XXL
    attribute = models.ForeignKey(ProductAttribute, on_delete=models.CASCADE, related_name="values")
    value = models.CharField(max_length=100)
    def __str__(self):
        return f'{self.attribute}: {self.value}'
    class Meta:
        verbose_name_plural='ویژگی-مقدار محصولات'
        verbose_name='ویژگی-مقدار محصولات'
#گونه محصول- یا نوع محصول
def random_code(n=4):
    return ''.join(random.choices(string.ascii_uppercase + string.digits, k=n))


class ProductVariant(BaseModel):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="variants")
    sku = models.CharField(max_length=100, unique=True, blank=True)
    price = models.DecimalField(max_digits=18, decimal_places=2)
    stock = models.DecimalField(max_digits=18, decimal_places=2, default=0)

    # 📌 Snapshot نهایی از محصول + ویژگی‌ها
    snapshot = JSONField(default=dict, blank=True)

    def __str__(self):
        return f"{self.product.name} ({self.sku})"
    class Meta:
        verbose_name_plural='نمونه محصول'
        verbose_name='نمونه محصولات'
    # TODO --> اضافه کردن عکس محصول و بارکد و ...
#ویژگیها برای یک گونه محصول
class ProductVariantAttributeValue(BaseModel):
    variant = models.ForeignKey(ProductVariant, on_delete=models.CASCADE, related_name="attributes")
    value = models.ForeignKey(ProductAttributeValue, on_delete=models.CASCADE)
    def __str__(self):
        return f'{self.variant}: {self.value}'
    class Meta:
        verbose_name_plural='ویژگیهای نمونه محصول'
        verbose_name='ویژگیهای نمونه محصول'
# سیستم فاکتور
class Order(BaseModel):
    STATUS_CHOICES = [
        ("draft", "موقت"),
        ("final", "نهایی"),
        ("paid", "پرداخت شده"),
        ("cancelled", "لغو شده"),
    ]

    PAYMENT_METHODS = [
        ("cash", "نقدی"),
        ("card", "کارت خوان"),
        ("bank", "انتقال بانکی"),
        ("online", "درگاه آنلاین"),
        ("credit", "اعتباری"),
        ("check", "چک"),
    ]

    company = models.ForeignKey(Company, on_delete=models.CASCADE)
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE)
    user = models.ForeignKey(OakUser, on_delete=models.CASCADE)

    # وضعیت سفارش
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="draft")

    # روش پرداخت
    payment_method = models.CharField(max_length=20, choices=PAYMENT_METHODS, null=True, blank=True)

    # فیلدهای قیمت نهایی
    subtotal = models.DecimalField(max_digits=18, decimal_places=2, default=0)
    discount = models.DecimalField(max_digits=18, decimal_places=2, default=0)
    tax = models.DecimalField(max_digits=18, decimal_places=2, default=0)
    shipping_cost = models.DecimalField(max_digits=18, decimal_places=2, default=0)
    total = models.DecimalField(max_digits=18, decimal_places=2, default=0)

    # Snapshot از مشتری (در زمان خرید)
    customer_snapshot = JSONField(default=dict, blank=True)

    def build_customer_snapshot(self):
        """snapshot کامل مشتری در لحظه ثبت فاکتور"""
        return {
            "id": self.customer.id,
            "name": self.customer.name,
            "phone": self.customer.phone,
            "address": self.customer.address,
            # می‌توانی هر فیلدی خواستی اضافه کنی
        }

    def calculate_totals(self):
        items = self.items.all()
        self.subtotal = sum(i.total_price for i in items)
        self.total = self.subtotal - self.discount + self.tax + self.shipping_cost

    def save(self, *args, **kwargs):
        # ایجاد snapshot مشتری فقط اولین بار
        if not self.customer_snapshot:
            self.customer_snapshot = self.build_customer_snapshot()

        super().save(*args, **kwargs)

        # بروزرسانی قیمت‌ها پس از ذخیره آیتم‌ها
        self.calculate_totals()
        super().save(update_fields=["subtotal", "total"])

    def __str__(self):
        return f"Order #{self.id} - {self.customer_snapshot.get('name')}"
    class Meta:
        verbose_name_plural = 'سرفاکتورها'
        verbose_name='سرفاکتورها'
#آیتم های فاکتور
class OrderItem(BaseModel):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="items")

    variant = models.ForeignKey(ProductVariant, on_delete=models.CASCADE)

    quantity = models.PositiveIntegerField(default=1)
    unit_price = models.DecimalField(max_digits=18, decimal_places=2, null=True, blank=True)
    total_price = models.DecimalField(max_digits=18, decimal_places=2, default=0)

    snapshot = models.JSONField(default=dict, blank=True)
    description = models.CharField(max_length=200, blank=True)

    @property
    def product(self):
        return self.variant.product  # ⬅ اینجا به صورت اتوماتیک محصول را می‌دهد

    def save(self, *args, **kwargs):

        if not self.unit_price:
            self.unit_price = self.variant.price

        self.total_price = self.unit_price * self.quantity

        super().save(*args, **kwargs)

        snap = self.variant.snapshot.copy()
        snap["purchase"] = {"unit_price_at_time": float(self.unit_price)}

        if snap != self.snapshot:
            self.snapshot = snap
            super().save(update_fields=["snapshot"])

    def __str__(self):
        return f"{self.product.name} x{self.quantity}"

    class Meta:
        verbose_name_plural = 'کالاهای فاکتورها'
        verbose_name='کالاهای فاکتور'
# سیستم ارسال
class Shipment(BaseModel):
    # company = models.ForeignKey(Company, on_delete=models.CASCADE)

    pass
class ShipmentItem(BaseModel):


    pass



