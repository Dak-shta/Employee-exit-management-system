from django.contrib import admin

# Register your models here.

from .models import Employee, Department, ExitTask, Profile
@admin.register(Employee)
class EmployeeAdmin(admin.ModelAdmin):
    readonly_fields = ['token'] 


admin.site.register(Department)
admin.site.register(ExitTask)
admin.site.register(Profile)
