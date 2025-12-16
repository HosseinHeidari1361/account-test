from django.contrib.auth.models import User
from django.shortcuts import render
from rest_framework import viewsets
from .models import TestUserInfo

from mytest.serializers import UserSerializer,TestUserInfoSerializer


class TestUserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all()
    serializer_class = UserSerializer

class TestUserInfoViewSet(viewsets.ModelViewSet):
    queryset = TestUserInfo.objects.all()
    serializer_class = TestUserInfoSerializer

# Create your views here.
