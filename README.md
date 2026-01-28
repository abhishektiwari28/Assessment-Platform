# Online Testing System - Setup Guide

## Prerequisites
- Python 3.8+
- pip
- Git

## Installation Commands

### Option 1: With Virtual Environment (Recommended)
```bash
# Clone repository
git clone <repository-url>
cd Exam-Trackor-System

# Create virtual environment
python -m venv venv

# Activate virtual environment (Windows)
venv\Scripts\activate

# Activate virtual environment (macOS/Linux)
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Create migrations
python manage.py makemigrations

# Apply migrations
python manage.py migrate

# Create superuser
python manage.py createsuperuser

# Load sample data
python create_sample_data.py

# Run server
python manage.py runserver
```

### Option 2: Without Virtual Environment
```bash
# Clone repository
git clone <repository-url>
cd Exam-Trackor-System

# Install dependencies globally
pip install -r requirements.txt

# Create migrations
python manage.py makemigrations

# Apply migrations
python manage.py migrate

# Create superuser
python manage.py createsuperuser

# Load sample data
python create_sample_data.py

# Run server
python manage.py runserver
```

## Access URLs
- Main Application: `http://127.0.0.1:8000/` (auto-redirects to OTS)
- Direct OTS URL: `http://127.0.0.1:8000/OTS/`
- Admin Panel: `http://127.0.0.1:8000/admin/`

## Demo Credentials
**Student Login:** `http://127.0.0.1:8000/OTS/login/`
- Username: `demo_user`
- Password: `demo123`

## Admin Credentials
**Admin Login:** `http://127.0.0.1:8000/admin/`
- Username: `admin`
- Password: (set during createsuperuser)

## Quick Test Commands
```bash
# Test database
python manage.py shell -c "from OTS.models import *; print(f'Categories: {Category.objects.count()}, Questions: {Question.objects.count()}')"

# Check migrations
python manage.py showmigrations

# Collect static files (if needed)
python manage.py collectstatic --noinput
```

## Troubleshooting Commands
```bash
# Reset database
del db.sqlite3
python manage.py migrate
python create_sample_data.py

# Clear migrations (if needed)
del OTS\migrations\0*.py
python manage.py makemigrations
python manage.py migrate

# Install missing dependencies
pip install Django==4.1.7
pip install Pillow==9.4.0
```


# admin login
http://127.0.0.1:8000/admin/

