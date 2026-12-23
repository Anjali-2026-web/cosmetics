from django.db import models
from django.contrib.auth.models import User


class UserRegistration(models.Model):

    GENDER_CHOICES = [
        ('Male', 'Male'),
        ('Female', 'Female'),
        ('Other', 'Other'),
    ] 
    username = models.CharField(max_length=100,primary_key=True)
    email = models.EmailField(unique=True)
    password = models.CharField(max_length=100)
    dob = models.DateField(null=True, blank=True)
    gender=models.CharField(max_length=10, choices=GENDER_CHOICES,null=True, blank=True)
    

    def __str__(self):
        return self.username
        
from django.db import models
from django.conf import settings


class BrandAccount(models.Model):

    APPROVAL_CHOICES = [
        ('Pending', 'Pending'),
        ('Approved', 'Approved'),
        ('Rejected', 'Rejected'),
    ]

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='brand_account'
    )

    brand_name = models.CharField(max_length=150, unique=True)
    description = models.TextField()
    official_email = models.EmailField(unique=True)

    approval_status = models.CharField(
        max_length=20,
        choices=APPROVAL_CHOICES,
        default='Pending'
    )

    registered_on = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.brand_name