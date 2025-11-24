from django.db import models
from django.contrib.auth.models import AbstractUser


class User(AbstractUser):
    full_name = models.CharField(max_length=50)
    username = models.EmailField(unique=True)
    phone_number = models.IntegerField(blank=True, null=True)

    def __str__(self) -> str:
        return self.full_name if self.full_name else self.username


class Feedback(models.Model):
    name = models.CharField(max_length=255)
    email = models.EmailField(null=True)
    phone_number = models.CharField(max_length=20)
    how_did_you_find_us = models.CharField(max_length=100)
    message = models.TextField()

    def __str__(self):
        return self.name
