from django.urls import path
from . import views

urlpatterns = [
    path('upload/', views.upload_excel, name='upload_excel'),


    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('hr/', views.hr_dashboard, name='hr_dashboard'),
    path('hod/', views.hod_dashboard, name='hod_dashboard'),
    path('approve-task/<int:task_id>/', views.approve_task, name='approve_task'),
    path('reject-task/<int:task_id>/', views.reject_task, name='reject_task'),
    path('employee/', views.employee_dashboard, name='employee_dashboard'),
    path('hr-approve/<int:emp_id>/', views.hr_approve, name='hr_approve'),
    path('hr-report/',views.hr_report,name='hr-report'),
    path('hr-incomplete/', views.hr_incomplete, name='hr_incomplete'),
    path('hr-bulk-action/', views.hr_bulk_action, name='hr_bulk_action'),
    path('track/<uuid:token>/', views.track_exit, name='track_exit'),
# path('approve/<uuid:token>/', views.approve_exit, name='approve_exit'),
    

]