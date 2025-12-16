# urls.py
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    ProductViewSet, ProductVariantViewSet, ProductAttributeViewSet,
    ProductAttributeValueViewSet, OrderViewSet
)

router = DefaultRouter()
router.register(r"products", ProductViewSet, basename="product")
router.register(r"variants", ProductVariantViewSet, basename="variant")
router.register(r"attributes", ProductAttributeViewSet, basename="attribute")
router.register(r"attribute-values", ProductAttributeValueViewSet, basename="attributevalue")
router.register(r"orders", OrderViewSet, basename="order")

urlpatterns = [
    path("", include(router.urls)),
]
