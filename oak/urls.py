
from django.contrib import admin
from django.urls import path, include
from drf_spectacular.views import SpectacularAPIView, SpectacularRedocView, SpectacularSwaggerView
from rest_framework.routers import DefaultRouter
from core.views import OakUserViewSet, AuthViewSet

from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)

router = DefaultRouter()
# router.register(r'users', OakUserViewSet)
router.register(r'auth', AuthViewSet, basename='auth')

urlpatterns = [
    path('admin/', admin.site.urls),

    path('api/v1/', include(router.urls)),
    path('api/v1/auth-token/',TokenObtainPairView.as_view(), name='token_obtain_pair'),#login
    path('api/v1/auth-token/refresh-token/', TokenRefreshView.as_view(), name='token_refresh'),#refresh access token
    #-------------------------------------------------------------
    path('api/v1/sales/',include('sales.urls')),
    path('api/v1/core/',include('core.urls')),


    # -----------swager links--------------------------------------
        path('api/v1/schema/', SpectacularAPIView.as_view(), name='schema'),
    # Optional UI:
    path('api/v1/schema/swagger-ui/', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-ui'),
    path('api/v1/schema/redoc/', SpectacularRedocView.as_view(url_name='schema'), name='redoc'),
]
