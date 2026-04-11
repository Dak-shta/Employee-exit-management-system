# Exit Management System 🏢

A Django-based web application to manage employee exit formalities in a company.

---

## What It Does

When an employee resigns, HR uploads an Excel file. The system automatically:
- Creates employee records
- Starts exit workflow
- Notifies HoDs for clearance
- Tracks progress via token link
- HR gives final approval

---

## Three User Roles

| Role | What They Do |
|------|-------------|
| **HR** | Uploads employees, starts exit process, gives final approval |
| **HoD** | Approves/rejects clearance tasks for their department |
| **Employee** | Tracks exit status via token link (no login needed) |

---

## Features

- ✅ Excel upload for bulk employee import
- ✅ Automatic exit workflow trigger
- ✅ Role-based login and dashboards
- ✅ Department-wise clearance tasks
- ✅ Email notifications to employee and HoDs
- ✅ Token-based employee tracking (no password needed)
- ✅ Bulk start/complete exit formalities
- ✅ HR report of all exits
- ✅ Bootstrap UI

---

## Excel Format

Your upload Excel must have these columns:

| Name | Email | Department | Date of resignation | Last working day | Leave critical permissions | Proceed Exit formalities |
|------|-------|------------|--------------------|--------------------|---------------------------|--------------------------|
| Rahul | rahul@gmail.com | IT | 2026-03-21 | 2026-04-01 | FALSE | TRUE |

---

## Tech Stack

- **Backend** → Django 6
- **Frontend** → Bootstrap 5
- **Database** → SQLite (development)
- **Email** → SMTP (Gmail / Mailtrap)
- **Data Processing** → Pandas + OpenPyXL

---

## Setup Instructions

### 1. Clone the repo
```bash
git clone https://github.com/yourusername/exit-management-system.git
cd exit-management-system
```

### 2. Create virtual environment
```bash
python -m venv venv
venv\Scripts\activate        # Windows
source venv/bin/activate     # Mac/Linux
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Create `.env` file
Create a `.env` file in the root folder:
```
SECRET_KEY=your_django_secret_key
EMAIL_HOST_USER=your_email@gmail.com
EMAIL_HOST_PASSWORD=your_app_password
```

### 5. Run migrations
```bash
python manage.py makemigrations
python manage.py migrate
```

### 6. Create superuser
```bash
python manage.py createsuperuser
```

### 7. Run server
```bash
python manage.py runserver
```

### 8. Open browser
```
http://127.0.0.1:8000/
```

---

## Admin Setup

After running the server, go to `/admin/` and:

1. Create **Departments** with HoD name and email
2. Create **Users** for HR, HoD, and Employees
3. Assign **roles** in Profiles (HR / HOD / EMPLOYEE)
4. Assign **departments** to HoD profiles

---

## URL Structure

| URL | Description |
|-----|-------------|
| `/login/` | Login page |
| `/hr/` | HR dashboard |
| `/upload/` | Upload Excel |
| `/hr-incomplete/` | Incomplete formalities |
| `/hr-report/` | Exit report |
| `/hod/` | HoD dashboard |
| `/employee/` | Employee dashboard |
| `/track/{token}/` | Token-based tracking (no login) |

---

## Email Configuration

For development — print emails to terminal:
```python
EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend'
```

For production — use Gmail or Mailtrap:
```python
EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST = 'smtp.gmail.com'
EMAIL_PORT = 587
EMAIL_USE_TLS = True
```


---

## Made With ❤️ Using Django
