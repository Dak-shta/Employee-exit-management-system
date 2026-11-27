from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST
from django.contrib.auth.models import User
from django.conf import settings
# Create your views here.
import pandas as pd
from django.contrib import messages
from django.core.mail import send_mail
from .models import Employee, Department,ExitTask
from django.contrib.auth.decorators import login_required
from django.contrib.auth import authenticate, login,logout

from functools import wraps

def hr_required(view_func):
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('login')
        if request.user.profile.role != 'HR':
            return redirect('login')
        return view_func(request, *args, **kwargs)
    return wrapper

def hod_required(view_func):
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('login')
        if request.user.profile.role != 'HOD':
            return redirect('login')
        return view_func(request, *args, **kwargs)
    return wrapper

def employee_required(view_func):
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('login')
        if request.user.profile.role != 'EMPLOYEE':
            return redirect('login')
        return view_func(request, *args, **kwargs)
    return wrapper


def send_employee_email(employee):
    link = f"{settings.SITE_URL}/track/{employee.token}/"

    send_mail(
        "Exit Process Started",
        f"Hello {employee.name},\n\n"
        f"Your exit process has started.\n"
        f"Track your exit here: {link}",
        settings.DEFAULT_FROM_EMAIL,
        [employee.email]
    )


def send_hod_email(employee):
    departments = Department.objects.all()

    for dept in departments:
        link = f"{settings.SITE_URL}/hod/"

        send_mail(
            "Exit Approval Required",
            f"Hello {dept.hod_name},\n\n"
            f"Please review the exit tasks for {employee.name}.\n"
            f"Log in to your HoD dashboard: {link}",
            settings.DEFAULT_FROM_EMAIL,
            [dept.hod_email]
        )

def start_exit_process(employee):
    departments=Department.objects.all()
    for dept in departments:
        ExitTask.objects.get_or_create(
            employee=employee,
            department=dept,
            defaults={"status":"Pending"}
   
        )
    employee.status = "In Progress"
    employee.save()
    send_employee_email(employee)
    send_hod_email(employee)
@hr_required
def upload_excel(request):
    if request.method == "POST":
        file = request.FILES.get('file')

        if not file:
            messages.error(request, "No file uploaded")
            return render(request, "hr/upload.html")

        try:
            data = pd.read_excel(file)

            required_columns = ['Name', 'Email', 'Department']
            for col in required_columns:
                if col not in data.columns:
                    messages.error(request, f"Missing column: {col}")
                    return render(request, "hr/upload.html")

            count = 0
            for _, row in data.iterrows():
                dept, _ = Department.objects.get_or_create(name=row['Department'])

                # get_or_create prevents duplicates
                emp, created = Employee.objects.get_or_create(
                    email=row['Email'],
                    defaults={
                        'name': row['Name'],
                        'department': dept,
                        'leave_critical_permissions': row.get('Leave critical permissions', False),
                        'proceed_exit_formalities': row.get('Proceed Exit formalities', False),
                         'resignation_date': row.get('Date of resignation', None),
    'last_working_day': row.get('Last working day', None),
                    }
                )

                # create Django user automatically
                user, user_created = User.objects.get_or_create(
                    username=row['Email'],
                    defaults={'email': row['Email']}
                )

                if user_created:
                    user.set_unusable_password()
                    user.save()

                    user.profile.role = 'EMPLOYEE'
                    user.profile.save()

                if created:
                    if emp.proceed_exit_formalities:
                        start_exit_process(emp)

                    if emp.leave_critical_permissions:
                        send_mail(
                            "Remove Permissions",
                            f"Remove access for {emp.email}",
                            settings.DEFAULT_FROM_EMAIL,    # ← from settings
                            [settings.PERMISSIONS_EMAIL]   
                            
                        )

                    count += 1

            messages.success(request, f"{count} employees uploaded successfully!")

        except Exception as e:
            messages.error(request, f"Error: {str(e)}")

    return render(request, "hr/upload.html")
def logout_view(request):
    logout(request)
    return redirect('login')

def login_view(request):
    error = None
    if request.method == "POST":
        username = request.POST['username']
        password = request.POST['password']
        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            role = user.profile.role
            if role == "HR":
                return redirect('hr_dashboard')
            elif role == "HOD":
                return redirect('hod_dashboard')
            else:
                return redirect('employee_dashboard')
        else:
            error = "Invalid username or password"

    return render(request, 'login.html', {'error': error})

@hr_required
def hr_dashboard(request):
    ready=[]
    employees = Employee.objects.filter(status='In Progress')  
    print("Employees in progress:", employees.count())
   
    for emp in employees:
        total = ExitTask.objects.filter(employee=emp).count()
        completed = ExitTask.objects.filter(employee=emp, status='Completed').count()
        print(f"{emp.name} → total: {total}, completed: {completed}")
        if completed == total and total > 0:
            ready.append(emp)
    
    return render(request, "hr/dashboard.html",{"employees": ready})
@hr_required
@require_POST
def hr_approve(request, emp_id):
    emp = get_object_or_404(Employee, id=emp_id)
    emp.status = "Completed"
    emp.save()
    return redirect('hr_dashboard')
@hr_required
def hr_report(request):
    employees = Employee.objects.filter(status__in=['In Progress', 'Completed'])
   
    
    report = []
    for e in employees:
        tasks = ExitTask.objects.filter(employee=e)
        report.append({
            'employee': e,
            'tasks': tasks
        })
    
    return render(request, "hr/report.html", {"report": report})

@hr_required
def hr_incomplete(request):
    employees = Employee.objects.filter(status__in=['Pending', 'In Progress'])
    return render(request, "hr/incomplete.html", {"employees": employees})

@hod_required
def hod_dashboard(request):
    tasks=ExitTask.objects.filter(department=request.user.profile.department,status='Pending')
    return render(request, "hod/dashboard.html",{"tasks":tasks})


@hod_required
@require_POST
def approve_task(request, task_id):
    task = get_object_or_404(
        ExitTask,
        id=task_id,
        department=request.user.profile.department
    )

    task.status = 'Completed'
    task.remarks = request.POST.get('remarks', '')
    task.save()

    messages.success(request, "Task approved successfully!")
    return redirect('hod_dashboard')


@hod_required
@require_POST
def reject_task(request, task_id):
    task = get_object_or_404(
        ExitTask,
        id=task_id,
        department=request.user.profile.department
    )

    task.status = 'Rejected'
    task.remarks = request.POST.get('remarks', '')
    task.save()

    messages.success(request, "Task rejected successfully!")
    return redirect('hod_dashboard')


@employee_required
def employee_dashboard(request):
    print("Logged in user email:", request.user.email)
    emp = Employee.objects.get(email=request.user.email)
    tasks = ExitTask.objects.filter(employee=emp)
    return render(request, "employee/dashboard.html", {
        "emp": emp,
        "tasks": tasks
    })

@hr_required
def hr_bulk_action(request):
    if request.method == "POST":
        action = request.POST.get('action')
        selected = request.POST.getlist('selected_employees')

        for emp_id in selected:
            emp = Employee.objects.get(id=emp_id)

            if action == 'start':
                start_exit_process(emp)
            elif action == 'complete':
                emp.status = 'Completed'
                emp.save()

        messages.success(request, f"Action '{action}' applied to {len(selected)} employees!")
    return redirect('hr_incomplete')

def track_exit(request, token):
    emp = Employee.objects.get(token=token)
    tasks = ExitTask.objects.filter(employee=emp)
    return render(request, "track.html", {
        "emp": emp,
        "tasks": tasks
    })

# def approve_exit(request, token):
#     emp = Employee.objects.get(token=token)
#     tasks = ExitTask.objects.filter(employee=emp)
#     return render(request, "approve.html", {
#         "emp": emp,
#         "tasks": tasks
#     })