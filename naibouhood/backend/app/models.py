from django.db import models
from django.contrib.auth.models import AbstractUser

class Reg(AbstractUser):

    ROLE_CHOICES = [
        ('user', 'User'),
        ('volunteer', 'Volunteer'),
        ('emergency contact','Emergency Contact'),
    ]

    role = models.CharField(max_length=20, choices=ROLE_CHOICES)

    phone = models.CharField(max_length=15)
    address = models.TextField(blank=True, null=True)
    age = models.IntegerField(blank=True, null=True)
    location = models.CharField(max_length=100, blank=True, null=True)

    # ✅ ONE FAMILY PER USER
    family_member = models.ForeignKey(
        'self',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='assigned_users'
    )


class VolunteerProfile(models.Model):
    user = models.OneToOneField(Reg, on_delete=models.CASCADE)
    license = models.ImageField(upload_to='licenses/', blank=True, null=True)


class Request(models.Model):
    TYPE_CHOICES = [
        ('emergency', 'Emergency'),
        ('normal', 'Normal'),
    ]

    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('assigned', 'Assigned'),
        ('completed', 'Completed'),
    ]

    user = models.ForeignKey(Reg, on_delete=models.CASCADE, related_name='requests')
    volunteer = models.ForeignKey(Reg, on_delete=models.SET_NULL, null=True, blank=True)

    type = models.CharField(max_length=20, choices=TYPE_CHOICES)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')

    description = models.TextField()
    location = models.CharField(max_length=255)
    created_at = models.DateTimeField(auto_now_add=True)


class Report(models.Model):
    request = models.ForeignKey(Request, on_delete=models.CASCADE)
    volunteer = models.ForeignKey(Reg, on_delete=models.CASCADE)

    description = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Report by {self.volunteer.username}"
    
    
class EmergencyContact(models.Model):
    
    # USER WHO ADDED CONTACT
    user = models.OneToOneField(
        Reg,
        on_delete=models.CASCADE,
        related_name='contact'
    )

    # LOGIN ACCOUNT OF EMERGENCY CONTACT
    login_account = models.OneToOneField(
        Reg,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='emergency_login'
    )

    name = models.CharField(max_length=100)

    email = models.EmailField(blank=True, null=True)

    phone = models.CharField(max_length=15)

    age = models.IntegerField(blank=True, null=True)

    address = models.TextField(blank=True, null=True)

    location = models.CharField(max_length=100, blank=True, null=True)

    relationship = models.CharField(
        max_length=50,
        blank=True,
        null=True
    )

    def __str__(self):
        return self.name