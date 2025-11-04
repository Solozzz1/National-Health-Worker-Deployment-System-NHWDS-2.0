# NHWDS Quick Start Guide

## Running the Application

### 1. Start the Development Server
```bash
python manage.py runserver
```

The server will start at: **http://127.0.0.1:8000/**

### 2. Access the Application
- **Landing Page:** http://127.0.0.1:8000/
- **Login:** http://127.0.0.1:8000/login/

## Common Django Commands

### Database Operations
```bash
# Create migrations for model changes
python manage.py makemigrations

# Apply migrations to database
python manage.py migrate

# Check for migration issues
python manage.py showmigrations
```

### User Management
```bash
# Create superuser (admin)
python manage.py createsuperuser

# Access Django admin panel
# http://127.0.0.1:8000/admin/
```

### System Checks
```bash
# Basic system check
python manage.py check

# Deployment checks (shows security warnings)
python manage.py check --deploy

# Validate all endpoints
python test_endpoints.py
```

### Data Management
```bash
# Open Django shell
python manage.py shell

# Example: Create a test user with profile
from django.contrib.auth.models import User
from nhwds.models import UserProfile

user = User.objects.create_user('username', 'email@example.com', 'password')
profile = UserProfile.objects.create(
    user=user,
    role='ADMIN',
    province='Harare',
    phone_number='0771234567'
)
```

## Application URLs

### Main Features
| Feature | URL | Permission Required |
|---------|-----|---------------------|
| Dashboard | /dashboard/ | Login |
| Workers Registry | /workers/ | Login |
| Facilities | /facilities/ | Login |
| Vacancies | /vacancies/ | Login |
| Postings/Transfers | /postings/ | Login |
| Incentives | /incentives/ | Login |
| Analytics | /analytics/ | Login |
| Reports | /reports/ | Login |
| Audit Trail | /audit/ | Login |
| Matching Engine | /matching/ | HR/Admin |
| User Management | /admin/users/ | Admin |

### User Roles
1. **ADMIN** - Full system access
2. **HR_OFFICER** - Province/district level management
3. **FACILITY_MANAGER** - Facility-specific operations
4. **VIEWER** - Read-only access

## Troubleshooting

### Template Errors
If you see `TemplateSyntaxError`, check for:
- Proper spacing in `{% if %}` comparisons: `{% if var == value %}`
- Closed tags: `{% if %}...{% endif %}`
- Proper template tag syntax

### Migration Issues
```bash
# Reset migrations (CAUTION: development only)
python manage.py migrate nhwds zero
python manage.py migrate

# If database is corrupted, delete db.sqlite3 and re-migrate
python manage.py migrate
python manage.py createsuperuser
```

### Server Won't Start
1. Check if port 8000 is in use
2. Verify Python version (3.12 required)
3. Check Django installation: `pip install -r requirements.txt`
4. Look for syntax errors in Python files

### No Workers/Facilities Show Up
The system uses role-based filtering. If you don't see data:
1. Check your user profile role
2. Verify province/district assignments match data
3. ADMIN and VIEWER roles see all data

## Testing the Application

### Manual Testing
1. Create a test user with ADMIN role
2. Add sample workers via `/workers/create/`
3. Add sample facilities via `/facilities/create/`
4. Create vacancies via `/vacancies/create/`
5. Test matching engine via `/matching/`

### Automated Testing
```bash
# Run endpoint validation
python test_endpoints.py

# Run Django tests (when available)
python manage.py test
```

## Key Features

### 1. Worker Management
- Register health workers
- Track qualifications and specializations
- Monitor deployment status
- Calculate hardship scores

### 2. Facility Management
- Register healthcare facilities
- Track facility types and capacity
- Monitor hardship index
- Calculate fill rates

### 3. Vacancy Management
- Post open positions
- Track required qualifications
- Monitor vacancy status
- Analyze critical positions

### 4. Posting/Transfer Workflow
- Create posting requests
- Admin review and approval
- Automatic worker assignment
- Vacancy status updates

### 5. Matching Engine
- Automated worker-to-vacancy matching
- Configurable matching thresholds
- Considers multiple factors:
  - Qualification match
  - Location preferences
  - Hardship scores
  - Years of experience

### 6. Reporting
- Quarterly posting reports
- Vacancy analysis
- Workforce distribution
- NHWA indicators
- CSV exports

## Getting Help

1. Check the [VALIDATION_REPORT.md](VALIDATION_REPORT.md) for detailed architecture
2. Review [FIXES_APPLIED.md](FIXES_APPLIED.md) for recent changes
3. Check Django logs in the console
4. Review the code documentation in views.py and models.py

## Development Workflow

1. Make changes to code
2. Run `python manage.py check` to validate
3. Create migrations if models changed
4. Test changes manually
5. Run `python test_endpoints.py` for validation
6. Commit changes

---

**Need more help?** Check the Django documentation at https://docs.djangoproject.com/
