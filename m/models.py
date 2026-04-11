from django.db import models
import uuid
# Create your models here.
class Department(models.Model):
    name = models.CharField(max_length=100)
    hod_name = models.CharField(max_length=100)
    hod_email = models.EmailField()

    def __str__(self):
        return self.name

class Employee(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField()
    department = models.ForeignKey(Department, on_delete=models.CASCADE)
    resignation_date = models.DateField(null=True, blank=True)
    last_working_day = models.DateField(null=True, blank=True)
    leave_critical_permissions = models.BooleanField(default=False)
    proceed_exit_formalities = models.BooleanField(default=False)
  
    status = models.CharField(max_length=50, default="Pending")
    token=models.UUIDField(default=uuid.uuid4,editable=False,unique=True)

    def __str__(self):
        return self.name





class ExitTask(models.Model):
    employee = models.ForeignKey(Employee,on_delete=models.CASCADE)
    department = models.ForeignKey(Department,on_delete=models.CASCADE)
    status = models.CharField(max_length=20)
    remarks = models.TextField(blank=True)
    timestamp = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.employee.name}-{self.department.name}"

from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver

@receiver(post_save, sender=Department)
def create_hod_user(sender, instance, created, **kwargs):
    if created:
        # create username from department name
        username = f"hod_{instance.name.lower().replace(' ', '_')}"
        
        # create user
        user, user_created = User.objects.get_or_create(
            username=username,
            defaults={'email': instance.hod_email or f"{username}@company.com"}
        )
        
        if user_created:
            user.set_password('Admin@123')
            user.save()
            
            # set profile
            user.profile.role = 'HOD'
            user.profile.department = instance
            user.profile.save()

class Profile(models.Model):
    ROLE_CHOICES = [
        ('HR', 'HR'),
        ('HOD', 'HoD'),
        ('EMPLOYEE', 'Employee'),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES)
    department = models.ForeignKey('Department', on_delete=models.SET_NULL, null=True, blank=True)

    def __str__(self):
        return self.user.username
    
from django.db.models.signals import post_save
from django.dispatch import receiver

@receiver(post_save, sender=User)
def create_profile(sender, instance, created, **kwargs):
    if created:
        Profile.objects.create(user=instance)