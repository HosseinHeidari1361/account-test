# serializers.py
from decimal import Decimal
from django.db import transaction
from rest_framework import serializers
from .models import (
    Product, ProductVariant, ProductAttribute, ProductAttributeValue,
    ProductVariantAttributeValue, Order, OrderItem
)
from django.db.models import F

# ----------------------
# Product & Attribute serializers (basic)
# ----------------------
class ProductAttributeValueSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductAttributeValue
        fields = ("id", "attribute", "value")


class ProductAttributeSerializer(serializers.ModelSerializer):
    values = ProductAttributeValueSerializer(many=True, read_only=True)
    class Meta:
        model = ProductAttribute
        fields = ("id", "company", "name", "values")


class ProductSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product
        fields = ("id", "company", "unit", "brand", "category", "name", "description")


# ----------------------
# ProductVariant serializer
# ----------------------
class ProductVariantSerializer(serializers.ModelSerializer):
    attributes = serializers.SerializerMethodField(read_only=True)
    class Meta:
        model = ProductVariant
        fields = ("id", "product", "sku", "price", "stock", "snapshot", "attributes")
        read_only_fields = ("sku", "snapshot", "attributes")

    def get_attributes(self, obj):
        # بازگرداندن attribute list از relation
        return [
            {
                "id": a.id,
                "attribute_id": a.value.attribute.id,
                "attribute_name": a.value.attribute.name,
                "value_id": a.value.id,
                "value": a.value.value,
            }
            for a in obj.attributes.select_related("value__attribute").all()
        ]


# ----------------------
# OrderItem serializers
# ----------------------

class OrderItemReadSerializer(serializers.ModelSerializer):
    class Meta:
        model = OrderItem
        fields = (
            "id", "variant", "quantity", "unit_price", "total_price",
            "snapshot", "description"
        )
        read_only_fields = fields


class OrderItemWriteSerializer(serializers.Serializer):
    variant = serializers.PrimaryKeyRelatedField(queryset=ProductVariant.objects.all())
    quantity = serializers.DecimalField(max_digits=18, decimal_places=3)
    unit_price = serializers.DecimalField(max_digits=18, decimal_places=2, required=False, allow_null=True)
    description = serializers.CharField(required=False, allow_blank=True, max_length=200)

    def validate_quantity(self, value):
        if value <= 0:
            raise serializers.ValidationError("Quantity must be greater than zero.")
        return value

    def validate(self, data):
        variant = data["variant"]
        qty = data["quantity"]
        # check stock if applicable
        if variant.stock is not None and variant.stock < qty:
            raise serializers.ValidationError(f"Not enough stock for variant {variant.pk}. Requested {qty}, available {variant.stock}.")
        return data


# ----------------------
# Order serializers
# ----------------------
class OrderReadSerializer(serializers.ModelSerializer):
    items = OrderItemReadSerializer(many=True, read_only=True) #, source="items"
    class Meta:
        model = Order
        fields = (
            "id", "company", "customer", "user", "status", "payment_method",
            "subtotal", "discount", "tax", "shipping_cost", "total",
            "customer_snapshot", "created_at", "items"
        )


class OrderWriteSerializer(serializers.ModelSerializer):
    items = OrderItemWriteSerializer(many=True, write_only=True)
    company = serializers.PrimaryKeyRelatedField(queryset=Product.objects.model.company.field.related_model.objects.all(), required=False)
    # above line uses an indirect way to reference Company model; if importable directly adjust it.
    # Simpler: if Company model accessible: from core.models import Company; then:
    # company = serializers.PrimaryKeyRelatedField(queryset=Company.objects.all(), required=False)

    class Meta:
        model = Order
        fields = (
            "id", "company", "customer", "payment_method", "status",
            "discount", "tax", "shipping_cost", "items"
        )
        read_only_fields = ("id",)

    def validate(self, data):
        items = data.get("items", [])
        if not items:
            raise serializers.ValidationError({"items": "Order must contain at least one item."})
        return data

    def create(self, validated_data):
        items_data = validated_data.pop("items")
        request = self.context.get("request")
        user = getattr(request, "user", None)

        # company resolution: prefer payload, fallback to user's company attribute if exists
        company = validated_data.pop("company", None)
        if company is None and user is not None:
            company = getattr(user, "company", None)
        if company is None:
            raise serializers.ValidationError({"company": "company must be provided or available from user."})

        customer = validated_data.pop("customer", None)
        if customer is None and user is not None:
            customer = getattr(user, "customer", None)
        if customer is None:
            raise serializers.ValidationError({"customer": "customer must be provided or available from user."})

        with transaction.atomic():
            order = Order.objects.create(company=company, customer=customer, user=user, **validated_data)

            # collect variant ids and lock them
            variant_ids = [int(i["variant"].pk) if isinstance(i["variant"], ProductVariant) else int(i["variant"]) for i in items_data]
            variants_qs = ProductVariant.objects.select_for_update().filter(pk__in=variant_ids)
            variants_map = {v.pk: v for v in variants_qs}

            subtotal = Decimal("0.00")
            for item in items_data:
                variant = item["variant"] if isinstance(item["variant"], ProductVariant) else variants_map.get(int(item["variant"]))
                if variant is None:
                    raise serializers.ValidationError("Variant not found or not available.")

                qty = Decimal(item["quantity"])
                unit_price = item.get("unit_price")
                if unit_price is None:
                    unit_price = variant.price
                else:
                    unit_price = Decimal(unit_price)

                description = item.get("description", "")

                order_item = OrderItem(
                    order=order,
                    variant=variant,
                    quantity=qty,
                    unit_price=unit_price,
                    description=description
                )
                order_item.save()  # model save builds snapshot and total_price

                # decrease stock (immediate commit)
                if variant.stock is not None:
                    variant.stock = variant.stock - qty
                    variant.save(update_fields=["stock"])

                subtotal += order_item.total_price

            order.subtotal = subtotal
            order.total = subtotal - (order.discount or Decimal("0.00")) + (order.tax or Decimal("0.00")) + (order.shipping_cost or Decimal("0.00"))
            order.save(update_fields=["subtotal", "total"])

            return order

    def to_representation(self, instance):
        return OrderReadSerializer(instance, context=self.context).data
