# views.py
from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated
from .models import Product, ProductVariant, ProductAttribute, ProductAttributeValue, Order
from .serializers import (
    ProductSerializer, ProductVariantSerializer, ProductAttributeSerializer,
    ProductAttributeValueSerializer, OrderReadSerializer, OrderWriteSerializer
)

class IsCompanyUserMixin:

    #TODO  ---> باید یک میکس این بهتر بنویسم تا کاربر را علاوه بر لاگ این بودن از جهات دیگر جک کند
    """
    می‌توانید این mixin را برای محدود کردن queryset بر اساس user.company گسترش دهی.
    در اینجا فقط نمونه ساده‌ای آورده شده.
    """
    def get_queryset(self):
        qs = super().get_queryset()
        user = getattr(self.request, "user", None)
        if user:
            user_company = getattr(user, "company", None)
            if user_company:
                qs = qs.filter(company=user_company)
        return qs

class ProductViewSet(IsCompanyUserMixin, viewsets.ModelViewSet):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer
    # permission_classes = [IsAuthenticated]


class ProductVariantViewSet(IsCompanyUserMixin, viewsets.ModelViewSet):
    queryset = ProductVariant.objects.all().select_related("product")
    serializer_class = ProductVariantSerializer
    # permission_classes = [IsAuthenticated]


class ProductAttributeViewSet(IsCompanyUserMixin, viewsets.ModelViewSet):
    queryset = ProductAttribute.objects.all()
    serializer_class = ProductAttributeSerializer
    # permission_classes = [IsAuthenticated]


class ProductAttributeValueViewSet(IsCompanyUserMixin, viewsets.ModelViewSet):
    queryset = ProductAttributeValue.objects.all()
    serializer_class = ProductAttributeValueSerializer
    # permission_classes = [IsAuthenticated]


class OrderViewSet(viewsets.ModelViewSet):
    queryset = Order.objects.all().order_by("-created_at")
    # permission_classes = [IsAuthenticated]

    def get_serializer_class(self):
        if self.action in ("create",):
            return OrderWriteSerializer
        return OrderReadSerializer

    def get_queryset(self):
        qs = super().get_queryset()
        user = self.request.user
        if user:
            user_company = getattr(user, "company", None)
            if user_company:
                qs = qs.filter(company=user_company)
        return qs
