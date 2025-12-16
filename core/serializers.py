from rest_framework import serializers
from django.contrib.auth import get_user_model



from .models import (
    Company,
    OakUser,
    MembershipProfile,
    Role,
    Apps,
    Customer
)


# class OakUserSerializer(serializers.ModelSerializer):
#
#     class Meta:
#         model = OakUser
#         fields = '__all__'
#         read_only_fields = ['id','username']


User = get_user_model() # return AUTH_USER_MODEL ke OakUser hast


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ("id", "username", "email", "first_name", "last_name")
        read_only_fields = ("id",)


class LoginSerializer(serializers.Serializer):
    username = serializers.CharField(write_only=True)
    password = serializers.CharField(write_only=True, style={'input_type': 'password'})
    company = serializers.CharField(write_only=True)


class CompanySerializer(serializers.ModelSerializer):
    class Meta:
        model = Company
        fields = '__all__'
        read_only_fields = ('created_at', 'updated_at')



class OakUserSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, required=False)

    class Meta:
        model = OakUser
        fields = (
            'id',
            'username',
            'email',
            'first_name',
            'last_name',
            'phone',
            'date_of_birth',
            'profile_picture',
            'bio',
            'city',
            'country',
            'is_verified',
            'email_verified',
            'last_activity',
            'password',
        )

    def create(self, validated_data):
        password = validated_data.pop('password', None)
        user = OakUser(**validated_data)
        if password:
            user.set_password(password)
        user.save()
        return user

class MembershipProfileSerializer(serializers.ModelSerializer):
    user_detail = OakUserSerializer(source='user', read_only=True)
    company_detail = CompanySerializer(source='company', read_only=True)

    class Meta:
        model = MembershipProfile
        fields = (
            'id',
            'user',
            'company',
            'user_detail',
            'company_detail',
            'department',
            'notes',
            'is_active',
            'created_at',
        )

class RoleSerializer(serializers.ModelSerializer):
    membership_detail = MembershipProfileSerializer(
        source='membership',
        read_only=True
    )

    class Meta:
        model = Role
        fields = (
            'id',
            'role_name',
            'role_description',
            'membership',
            'membership_detail',
            'created_at',
        )

class AppsSerializer(serializers.ModelSerializer):
    company_detail = CompanySerializer(source='company', read_only=True)

    class Meta:
        model = Apps
        fields = (
            'id',
            'app_name',
            'company',
            'company_detail',
        )

class CustomerSerializer(serializers.ModelSerializer):
    company_detail = CompanySerializer(source='company', read_only=True)

    class Meta:
        model = Customer
        fields = (
            'id',
            'company',
            'company_detail',
            'name',
            'phone',
            'email',
            'address',
        )

