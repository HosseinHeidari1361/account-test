from django.contrib import admin
from django.contrib.admin import ModelAdmin
from django.contrib.auth.admin import UserAdmin

from .models import *

#-------< company >---------------
class CompanyAdmin(admin.ModelAdmin):
    model = Company
    # fields = '__all__'
admin.site.register(Company, CompanyAdmin)

class MembeshipTabularInline(admin.TabularInline):
    model= MembershipProfile

class RoleTabularInline(admin.TabularInline):
    model= Role
class MemberShipProfileAdmin(admin.ModelAdmin):
    model = MembershipProfile
    # list_display = ['__all__']
    inlines = [RoleTabularInline]


class CustomUserAdmin(UserAdmin):
    # add_form = CustomUserCreationForm
    # form = CustomUserChangeForm
    model = OakUser
    inlines = [MembeshipTabularInline]
    list_display = ['username', 'email', 'phone', 'is_staff', 'is_active']
    list_filter = ['is_staff', 'is_active', 'city']

    fieldsets = UserAdmin.fieldsets + (
        ('اطلاعات اضافی', {
            'fields': ('phone', 'date_of_birth', 'bio', 'city', 'country', 'profile_picture')
        }),
    )

    add_fieldsets = UserAdmin.add_fieldsets + (
        ('اطلاعات اضافی', {
            'fields': ('phone', 'email', 'first_name', 'last_name')
        }),
    )


admin.site.register(OakUser, CustomUserAdmin)
#-------< Oak user >---------------
class RoleAdmin(admin.ModelAdmin):
    model = Role

admin.site.register(Role, RoleAdmin)





admin.site.register(MembershipProfile, MemberShipProfileAdmin)


#------< customer > -----------
class CustomUserAdmin(ModelAdmin):
    model = Customer
admin.site.register(Customer, CustomUserAdmin)



# # class MembeshipTabularInline(admin.TabularInline):
# #     model= MembershipProfile
# class UserProfileAdmin(admin.ModelAdmin):
#     model = UserProfile
#     # inlines = [MembeshipTabularInline]
#
#
# admin.site.register(UserProfile, UserProfileAdmin)
# admin.site.register(OakUser)
#
# # class UserAdmin(admin.ModelAdmin):
# #     model = User
# #     fields = '__all__'
# #     inlines = [MemberShipProfileTabularInline,UserProfileAdmin]
# # admin.site.register(User, UserAdmin )
