# CivicEye MVP

A minimal web platform for civic issue reporting and management. Citizens can submit civic complaints with photos, and authorities can track and manage these issues through a simple dashboard.

## 📋 Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Technology Stack](#technology-stack)
- [Installation](#installation)
- [Setup Instructions](#setup-instructions)
- [Usage Guide](#usage-guide)
- [Project Structure](#project-structure)
- [Database Models](#database-models)
- [Development](#development)
- [Testing](#testing)
- [Deployment Notes](#deployment-notes)
- [Contributing](#contributing)
- [License](#license)

## 🎯 Overview

CivicEye MVP is a bare-minimum web platform designed to validate the core workflow of civic issue reporting. The platform allows citizens to submit issues with photos, and provides authorities with a dashboard to track and update issue statuses.

**Goal**: Validate if citizens will report legitimate issues and if authorities will respond within the platform.

## ✨ Features

### Citizen Features
- **User Registration**: Sign up with name, email, and password
- **Issue Submission**: Submit civic issues with:
  - Title (max 100 characters)
  - Description
  - Location (free text)
  - Up to 3 photos (optional, max 10MB each)
- **My Issues Dashboard**: View all submitted issues with status tracking
- **Issue Details**: View full issue information, photos, status history, and authority comments
- **Settings**: Update profile (name, email) and change password

### Authority Features
- **Issue Dashboard**: View all submitted issues in a table format
- **Status Filtering**: Filter issues by status (Submitted, In Progress, Resolved, Rejected)
- **Issue Management**: 
  - View complete issue details
  - Update issue status with workflow validation
  - Add comments to issues
- **Settings**: Update profile and change password

### Status Workflow
- **Submitted** → Can be changed to: In Progress (comment required) or Rejected (comment required)
- **In Progress** → Can be changed to: Resolved (comment optional)
- **Resolved** → No further changes allowed
- **Rejected** → No further changes allowed

## 🛠 Technology Stack

- **Backend**: Django 5.2.8
- **Frontend**: Django Templates with modern CSS
- **Database**: SQLite (development)
- **Image Processing**: Pillow 12.0.0
- **Python**: 3.13+

## 📦 Installation

### Prerequisites
- Python 3.13 or higher
- pip (Python package manager)
- Virtual environment (recommended)

### Step 1: Clone or Navigate to Project
```bash
cd "path/to/civiceye"
```

### Step 2: Create Virtual Environment
```bash
# Windows
python -m venv venv

# Linux/Mac
python3 -m venv venv
```

### Step 3: Activate Virtual Environment
```bash
# Windows
.\venv\Scripts\activate

# Linux/Mac
source venv/bin/activate
```

### Step 4: Install Dependencies
```bash
pip install -r requirements.txt
```

## 🚀 Setup Instructions

### 1. Database Setup
```bash
# Create migrations
python manage.py makemigrations

# Apply migrations
python manage.py migrate
```

### 2. Create Superuser
```bash
python manage.py createsuperuser
```
Follow the prompts to create an admin account.

### 3. Create Authority User
You can create an authority user in two ways:

**Option A: Via Django Admin**
1. Start the server: `python manage.py runserver`
2. Navigate to `http://127.0.0.1:8000/admin/`
3. Log in with your superuser credentials
4. Go to "Custom users" → "Add Custom user"
5. Create a user and set `User type` to "Authority"

**Option B: Via Django Shell**
```bash
python manage.py shell
```
Then run:
```python
from issues.models import CustomUser
user = CustomUser.objects.create_user(
    username='authority1',
    email='authority@example.com',
    password='yourpassword',
    user_type='authority'
)
exit()
```

### 4. Run Development Server
```bash
python manage.py runserver
```

The application will be available at `http://127.0.0.1:8000/`

## 📖 Usage Guide

### For Citizens

1. **Sign Up**
   - Navigate to the home page
   - Click "Sign Up"
   - Fill in username, name, email, and password
   - Submit the form

2. **Submit an Issue**
   - Log in to your account
   - Click "Submit Issue" in the navigation
   - Fill in:
     - Title (required, max 100 characters)
     - Description (required)
     - Location (required, free text)
     - Photos (optional, up to 3, max 10MB each)
   - Click "Submit Issue"

3. **View Your Issues**
   - Click "My Issues" in the navigation
   - View all your submitted issues with their current status
   - Click "View" to see detailed information

4. **Track Issue Progress**
   - View status history to see all status changes
   - Read authority comments
   - View uploaded photos

5. **Update Settings**
   - Click "Settings" in the navigation
   - Update your name or email
   - Change your password

### For Authorities

1. **Log In**
   - Use your authority account credentials
   - You'll be redirected to the dashboard

2. **View All Issues**
   - The dashboard shows all submitted issues
   - Use the status filter to view specific statuses
   - Click "View" to see issue details

3. **Update Issue Status**
   - Open an issue detail page
   - Select new status from dropdown
   - Add a comment (required for In Progress/Rejected)
   - Click "Update Status"

4. **Add Comments**
   - Scroll to "Add Comment" section
   - Enter your comment
   - Click "Add Comment"

5. **Manage Settings**
   - Click "Settings" in the navigation
   - Update profile information
   - Change password

## 📁 Project Structure

```
civiceye/
├── civiceye/              # Django project settings
│   ├── __init__.py
│   ├── settings.py        # Project settings
│   ├── urls.py            # Main URL configuration
│   ├── wsgi.py
│   └── asgi.py
├── issues/                # Main application
│   ├── __init__.py
│   ├── models.py          # Database models
│   ├── views.py           # View functions
│   ├── forms.py           # Form classes
│   ├── urls.py            # App URL patterns
│   ├── admin.py           # Admin configuration
│   ├── decorators.py      # Custom decorators
│   └── migrations/        # Database migrations
├── templates/             # HTML templates
│   └── issues/
│       ├── base.html      # Base template
│       ├── home.html
│       ├── signup.html
│       ├── login.html
│       ├── submit_issue.html
│       ├── my_issues.html
│       ├── issue_detail.html
│       ├── settings.html
│       └── authority/
│           ├── dashboard.html
│           ├── issue_detail.html
│           └── settings.html
├── static/                # Static files (CSS, JS, images)
├── media/                 # User uploaded files (created automatically)
├── db.sqlite3             # SQLite database
├── manage.py              # Django management script
├── requirements.txt       # Python dependencies
└── README.md              # This file
```

## 🗄 Database Models

### CustomUser
- Extends Django's AbstractUser
- `user_type`: 'citizen' or 'authority'

### Issue
- `title`: CharField (max 100 chars)
- `description`: TextField
- `location`: TextField (free text)
- `status`: CharField (submitted, in_progress, resolved, rejected)
- `user`: ForeignKey to CustomUser
- `created_at`: DateTimeField
- `updated_at`: DateTimeField

### IssuePhoto
- `issue`: ForeignKey to Issue
- `image`: ImageField
- `uploaded_at`: DateTimeField

### Comment
- `issue`: ForeignKey to Issue
- `author`: ForeignKey to CustomUser
- `text`: TextField
- `is_authority`: BooleanField
- `created_at`: DateTimeField

### StatusHistory
- `issue`: ForeignKey to Issue
- `old_status`: CharField (nullable)
- `new_status`: CharField
- `changed_by`: ForeignKey to CustomUser
- `changed_at`: DateTimeField
- `comment`: TextField (optional)

## 💻 Development

### Running the Development Server
```bash
python manage.py runserver
```

### Creating Migrations
```bash
python manage.py makemigrations
```

### Applying Migrations
```bash
python manage.py migrate
```

### Accessing Django Admin
1. Start the server
2. Navigate to `http://127.0.0.1:8000/admin/`
3. Log in with superuser credentials

### Django Shell
```bash
python manage.py shell
```

## 🧪 Testing

### Run System Checks
```bash
python manage.py check
```

### Create Test Data
You can create test data using Django admin or Django shell:

```python
from issues.models import CustomUser, Issue, IssuePhoto, StatusHistory

# Create a test citizen
citizen = CustomUser.objects.create_user(
    username='testcitizen',
    email='citizen@test.com',
    password='testpass123',
    user_type='citizen',
    first_name='Test Citizen'
)

# Create a test issue
issue = Issue.objects.create(
    title='Test Issue',
    description='This is a test issue description',
    location='123 Test Street',
    user=citizen,
    status='submitted'
)

# Create status history
StatusHistory.objects.create(
    issue=issue,
    old_status=None,
    new_status='submitted',
    changed_by=citizen
)
```

## 🚢 Deployment Notes

### Security Settings for Production

Before deploying, update `civiceye/settings.py`:

```python
# Security settings
DEBUG = False
ALLOWED_HOSTS = ['yourdomain.com', 'www.yourdomain.com']
SECRET_KEY = 'your-secret-key-here'  # Generate a secure key

# HTTPS settings
SECURE_SSL_REDIRECT = True
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
SECURE_HSTS_SECONDS = 31536000
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
SECURE_HSTS_PRELOAD = True
```

### Database
For production, consider using PostgreSQL instead of SQLite:
1. Install PostgreSQL adapter: `pip install psycopg2-binary`
2. Update `DATABASES` in `settings.py`
3. Run migrations

### Static Files
```bash
python manage.py collectstatic
```

### Media Files
Ensure the `media/` directory is writable and properly configured in your web server.

## 📝 Validation Rules

- **Title**: Required, max 100 characters
- **Description**: Required
- **Location**: Required
- **Photos**: Optional, max 3 files, 10MB each, image files only
- **Status Updates**: 
  - Submitted → In Progress/Rejected (comment required)
  - In Progress → Resolved (comment optional)
  - Resolved/Rejected → No further changes

## 🔒 Access Control

- **Citizens**: Can only view their own issues
- **Authorities**: Can view all issues
- **Citizens**: Cannot change issue status
- **Authorities**: Cannot delete issues
- **All users**: Must be logged in to access protected pages

## 🎨 Styling

The application uses modern CSS with:
- Gradient backgrounds
- Smooth transitions (0.3s ease)
- Enhanced shadows for depth
- Hover animations
- Light-tone color palette
- Responsive design

## 🤝 Contributing

This is an MVP project. For improvements:
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## 📄 License

This project is part of an MVP validation exercise. All rights reserved.

## 🐛 Known Limitations (By Design)

As per MVP requirements, the following features are intentionally excluded:
- ❌ Maps integration
- ❌ Categories/tags
- ❌ Email notifications
- ❌ SMS notifications
- ❌ Push notifications
- ❌ Multi-tier authority hierarchy
- ❌ Analytics dashboard
- ❌ Mobile app

All updates are visible only within the application. Users must log in to see changes.

## 📞 Support

For issues or questions, please refer to the Django documentation or create an issue in the project repository.

---

**CivicEye MVP** - Validating civic engagement through digital platforms.

