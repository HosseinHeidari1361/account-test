import uuid
from django.db import models
from django.contrib.auth.models import AbstractUser, User, PermissionsMixin
from .managers import *
from django.contrib.auth.base_user import BaseUserManager

class BaseModel(models.Model):
    # uuid = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_active = models.BooleanField(default=True)
    class Meta:
        abstract = True

class Company(BaseModel):
    name = models.CharField(max_length=200)
    ourCode = models.CharField( max_length=100, unique=True, db_index=True)
    registration_number = models.CharField(max_length=200)
    #TODO --> logo , ...

    # اطلاعات تماس
    address = models.TextField()
    phone = models.CharField(max_length=20)
    email = models.EmailField()
    objects= TenantManager()
    class Meta:
        verbose_name_plural = "شرکت ها"

    def __str__(self):
        return self.name






class OakUser(AbstractUser, PermissionsMixin):
    # ویژگی‌های جدید خود را اینجا اضافه کنید
    objects = MyManager()
    phone = models.CharField(max_length=15, blank=True, null=True)
    date_of_birth = models.DateField(blank=True, null=True)
    profile_picture = models.ImageField(upload_to='profile_pics/', blank=True, null=True)
    bio = models.TextField(max_length=500, blank=True)

    # فیلدهای مربوط به موقعیت جغرافیایی
    city = models.CharField(max_length=100, blank=True)
    country = models.CharField(max_length=100, blank=True)

    # فیلدهای مربوط به وضعیت
    is_verified = models.BooleanField(default=False)
    email_verified = models.BooleanField(default=False)

    # تاریخ‌های سفارشی
    last_activity = models.DateTimeField(auto_now=True)
    # USERNAME_FIELD = "username"
    REQUIRED_FIELDS = []

    class Meta:
        verbose_name='کاربران'
        verbose_name_plural='کاربر'
    def __str__(self):
        return f"{self.username} - {self.email}"

    def get_full_name(self):
        """متد سفارشی - می‌توانید override کنید"""
        return f"{self.first_name} {self.last_name}".strip()


#


class MembershipProfile(BaseModel):
    """
    پیوند کاربر به شرکت — اجازه می‌دهد یک user در چند company باشد با نقش متفاوت
    """

    user = models.ForeignKey(OakUser, on_delete=models.CASCADE,related_name='membership_profile')
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='membership_company')
    is_active = models.BooleanField(default=True)
    department = models.CharField(max_length=100)
    notes = models.TextField(blank=True)


    def __str__(self):
        return f'{self.company.name}+-->+{self.user.username}'
    class Meta:
        unique_together = ('user', 'company')
        verbose_name='پروفایل کاربران-شرکتها'
        verbose_name_plural='پروفایل کاربر-شرکت'

#
#

class Role(BaseModel):
    role_name = models.CharField(max_length=50)
    role_description = models.CharField(max_length=150)
    membership = models.ForeignKey(MembershipProfile, on_delete=models.CASCADE, related_name='roles')
    class Meta:
        verbose_name_plural='نقش کاربران'
        verbose_name='نقش ها'

    def __str__(self):
        return self.role_name
#
# class OakPermission(models.Model):
#     permission_name = models.CharField(max_length=50)
#     permission_description = models.CharField(max_length=150)
#     role = models.ForeignKey(Role, on_delete=models.CASCADE, related_name='permissions')
#     def __str__(self):
#         return self.permission_name
#
class Apps(models.Model):
    APPS=(
        ('ACCOUNTANT','حسابداری'),
        ('SALES','فروش'),
        ('CRM','ارتباط با مشتریان'),
        ('WAREHOUSE','انبار داری'),
        ('ATTENDANCE','حضور و غیاب'),

    )
    app_name = models.CharField(max_length=50, choices=APPS)
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='apps')
    def __str__(self):
        return self.app_name
    class Meta:
        verbose_name_plural='زیر سیستم ها'
        verbose_name='زیر سیستم'

class Customer(models.Model):
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='customers')
    name = models.CharField(max_length=50,null=True, blank=True)
    phone = models.CharField(max_length=15,null=True, blank=True)
    email = models.EmailField(null=True, blank=True)
    address = models.CharField(max_length=200,null=True, blank=True)
    def __str__(self):
        return self.name
    class Meta:
        verbose_name='مشتریان شرکتها'
        verbose_name_plural = 'مشتریان شرکتها'
