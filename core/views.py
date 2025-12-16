from rest_framework import viewsets

from .models import OakUser, MembershipProfile, Company
from .serializers import OakUserSerializer
from django.contrib.auth import authenticate
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework_simplejwt.tokens import RefreshToken

from .serializers import UserSerializer, LoginSerializer, User



# class OakUserViewSet(viewsets.ModelViewSet):
#     queryset = OakUser.objects.all()
#     serializer_class = OakUserSerializer
#     permission_classes = [IsAuthenticated]

from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated
from .models import (
    Company,
    OakUser,
    MembershipProfile,
    Role,
    Apps,
    Customer
)
from .serializers import (
    CompanySerializer,
    OakUserSerializer,
    MembershipProfileSerializer,
    RoleSerializer,
    AppsSerializer,
    CustomerSerializer
)

class CompanyViewSet(viewsets.ModelViewSet):
    queryset = Company.objects.all()
    serializer_class = CompanySerializer
    # permission_classes = [IsAuthenticated]


class OakUserViewSet(viewsets.ModelViewSet):
    queryset = OakUser.objects.all()
    serializer_class = OakUserSerializer
    # permission_classes = [IsAuthenticated]


class MembershipProfileViewSet(viewsets.ModelViewSet):
    queryset = MembershipProfile.objects.select_related(
        'user', 'company'
    ).all()
    serializer_class = MembershipProfileSerializer
    # permission_classes = [IsAuthenticated]


class RoleViewSet(viewsets.ModelViewSet):
    queryset = Role.objects.select_related(
        'membership__user',
        'membership__company'
    ).all()
    serializer_class = RoleSerializer
    # permission_classes = [IsAuthenticated]

class AppsViewSet(viewsets.ModelViewSet):
    queryset = Apps.objects.select_related('company').all()
    serializer_class = AppsSerializer
    # permission_classes = [IsAuthenticated]

class CustomerViewSet(viewsets.ModelViewSet):
    queryset = Customer.objects.select_related('company').all()
    serializer_class = CustomerSerializer
    # permission_classes = [IsAuthenticated]


"""
پیاده‌سازی ورود (login) و خروج (logout) کاربر با Django REST Framework و JWT

پیش‌نیازها:
1. نصب پکیج‌ها:
   pip install django djangorestframework djangorestframework-simplejwt

2. settings.py:
   INSTALLED_APPS += [
       'rest_framework',
   ]

   REST_FRAMEWORK = {
       'DEFAULT_AUTHENTICATION_CLASSES': (
           'rest_framework_simplejwt.authentication.JWTAuthentication',
       ),
       'DEFAULT_PERMISSION_CLASSES': (
           'rest_framework.permissions.IsAuthenticated',
       ),
   }

فایل کد:
"""


# serializers.py


# views.py

class AuthViewSet(viewsets.GenericViewSet):
    serializer_class = UserSerializer
    queryset = User.objects.all()

    def get_permissions(self):
        if self.action in ['login', 'signup']:
            return [AllowAny()]
        return [IsAuthenticated()]

    @action(detail=False, methods=['post'], permission_classes=[AllowAny])
    def login(self, request):
        """

        :param request: username and password
        :return: pair token as access and refresh token
        """
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        username = serializer.validated_data['username']
        password = serializer.validated_data['password']
        company = serializer.validated_data['company']
        cmp = Company.objects.filter(ourCode=company,is_active=True).first()


        user = authenticate(request=request, username=username, password=password)
        # if user and cmp:
        membership = MembershipProfile.objects.filter(user=user, company=cmp, is_active=True).first()

        if user is None or not membership:
            return Response({'detail': 'نام کاربری یا رمز عبور یا کد شرکت نادرست است.'},
                                status=status.HTTP_401_UNAUTHORIZED)

        refresh = RefreshToken.for_user(user)
        user_data = UserSerializer(user).data
        return Response({
            'refresh': str(refresh),
            'access': str(refresh.access_token),
            'user': user_data,
            'company': company,
            'detail': 'ورود با موفقیت انجام شد'
        }, status=status.HTTP_200_OK)


@action(detail=False, methods=['post'], permission_classes=[IsAuthenticated])
def logout(self, request):
    print(request)
    """برای JWT logout واقعی نیاز به blacklist داریم (اختیاری)"""
    try:
        print(request.data)
        refresh_token = request.data.get('refresh')
        token = RefreshToken(refresh_token)
        token.blacklist()  # نیاز به rest_framework_simplejwt.token_blacklist دارد
    except Exception:
        return Response({'detail': 'توکن نامعتبر یا خالی است.'}, status=status.HTTP_400_BAD_REQUEST)
    return Response({'detail': 'خروج با موفقیت انجام شد.'}, status=status.HTTP_200_OK)


@action(detail=False, methods=['post'], permission_classes=[AllowAny])
def signup(self, request):
    data = request.data
    username = data.get('username')
    password = data.get('password')
    email = data.get('email', '')

    if not username or not password:
        return Response({'detail': 'username و password لازم است.'}, status=status.HTTP_400_BAD_REQUEST)

    if User.objects.filter(username=username).exists():
        return Response({'detail': 'این نام کاربری قبلاً استفاده شده است.'}, status=status.HTTP_400_BAD_REQUEST)

    user = User.objects.create_user(username=username, password=password, email=email)
    refresh = RefreshToken.for_user(user)
    return Response({
        'refresh': str(refresh),
        'access': str(refresh.access_token),
        'user': UserSerializer(user).data
    }, status=status.HTTP_201_CREATED)
