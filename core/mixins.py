from django.db.models.expressions import result

from .models import Company,MembershipProfile,OakUser





class MembershipMixin(object):
    def has_membership(self,request):
        user = request.user
        if not user.is_authenticated:
            return {
                'result': False,
                'message': 'کاربر لاگ این نیست'
            }
        requested_company = getattr(request, 'company', None)

        cmp = Company.objects.get(ourCode=requested_company, is_active=True)
        if not cmp:
            return {
                'result': False,
                'detail': 'شرکت یافت نشد'
            }
        memship = MembershipProfile.objects.filter(user=user, cmp=cmp, is_active=True).first()
        if memship and user.is_Authenticated:
            return {
                'result': True,
                'detail': 'کاربر و شرکت معتبر است'
            }

class OakPermissionMixin(MembershipMixin):
    def has_permission(self,request,instance):
        user = request.user
        if not self.has_membership(request).get('result', False):
            return {
                'result':False,
                'detail':'اشکالی در ورود شما به وجود آمده است. دوباره لاگ این کنید'
            }
        return True #TODO--> chek if user has permision or not