from rest_framework.routers import DefaultRouter
from .views import *

router = DefaultRouter()
router.register('companies', CompanyViewSet)
router.register('users', OakUserViewSet)
router.register('memberships', MembershipProfileViewSet)
router.register('roles', RoleViewSet)
router.register('apps', AppsViewSet)
router.register('customers', CustomerViewSet)

urlpatterns = router.urls
