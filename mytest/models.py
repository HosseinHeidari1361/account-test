from django.contrib.auth.models import User
from django.db import models
from core.models import OakUser

class TestUserInfo(models.Model):
    name = models.CharField(max_length=100)
    age = models.IntegerField()
    user = models.OneToOneField(OakUser, on_delete=models.CASCADE,related_name='mytestuser')
    def __str__(self):
        return self.name
