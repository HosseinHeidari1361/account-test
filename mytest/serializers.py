from django.contrib.auth.models import User
from rest_framework import serializers
from rest_framework.serializers import ModelSerializer
from .models import TestUserInfo


class TestUserInfoSerializer(ModelSerializer):
    class Meta:
        model = TestUserInfo
        fields = '__all__'


class  UserSerializer(ModelSerializer):

    mytestuser = TestUserInfoSerializer(read_only=True)
    class Meta:
        model = User
        fields = '__all__'


