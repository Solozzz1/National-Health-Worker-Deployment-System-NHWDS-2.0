# NHWDS Quick Reference Guide

**Last Updated:** October 13, 2025
**System Status:** ✅ Fully Functional & Ready for UAT

---

## Quick Start

### 1. Start the Server
```bash
cd "c:\Users\SolTech Hub\Desktop\2025\pending projects\yemurai"
python manage.py runserver
```
Access at: **http://localhost:8000/**

### 2. Test Users (Password: `testpass123`)
- **test_admin** - Admin (full access)
- **test_hr** - HR Officer (provincial scope)
- **test_facility** - Facility Manager (facility scope)
- **test_viewer** - Viewer (read-only)

### 3. Run All Tests
```bash
python run_all_tests.py
```

---

## Test Results at a Glance

```
✅ 113/113 Tests Passed (100%)
✅ 45/45 Templates Valid
✅ 0 Errors Found
✅ All Features Working
✅ Ready for UAT
```

---

## Key Documents

| Document | Purpose | Pages |
|----------|---------|-------|
| [SYSTEM_STATUS_REPORT.md](SYSTEM_STATUS_REPORT.md) | Complete system overview | ~50 |
| [COMPREHENSIVE_TEST_REPORT.md](COMPREHENSIVE_TEST_REPORT.md) | All test results | ~5 |
| [SESSION_SUMMARY.md](SESSION_SUMMARY.md) | What was accomplished | ~15 |
| [FEATURES_DOCUMENTATION.md](FEATURES_DOCUMENTATION.md) | User guide | 60 |
| [TESTING_GUIDE.md](TESTING_GUIDE.md) | Testing procedures | 50 |
| [QUICK_START.md](QUICK_START.md) | Setup instructions | 15 |

---

## Test Scripts

| Script | Tests | Purpose |
|--------|-------|---------|
| `run_all_tests.py` | ALL | Master test runner |
| `validate_templates.py` | 45 | Template validation |
| `end_to_end_tests.py` | 26 | Integration testing |
| `authenticated_workflow_tests.py` | 24 | User workflows |
| `admin_user_management_tests.py` | 18 | Admin CRUD |

---

## System Statistics

```
Users:          11
Health Workers: 150
Facilities:     40
Postings:       70
Vacancies:      50
Audit Logs:     59+
Templates:      45
URLs:           42
```

---

## Features Implemented

### ✅ Authentication
- Login/Logout
- Password Reset (email-based)
- User Profile Management
- Change Password
- Session Management (12-hour timeout)

### ✅ Admin User Management
- Create users
- Edit users (info, role, permissions)
- Delete users
- Reset passwords
- Activate/deactivate accounts
- Search and filter users

### ✅ Role-Based Access
- ADMIN - Full access + user management
- HR_OFFICER - Provincial scope
- FACILITY_MANAGER - Facility scope
- VIEWER - Read-only analytics

### ✅ Core Features
- Health Workers Management
- Facilities Management
- Postings & Transfers
- Vacancy Tracking
- Matching Algorithm
- Analytics & Reports
- Audit Logging

### ✅ Email Notifications
- Posting created
- Posting approved/rejected
- Worker assignment
- Vacancy filled
- Matching results
- Password reset

---

## Quick Commands

### Django Management
```bash
# Start server
python manage.py runserver

# Create superuser
python manage.py createsuperuser

# Run migrations
python manage.py migrate

# Check system
python manage.py check

# Django shell
python manage.py shell
```

### Testing
```bash
# All tests
python run_all_tests.py

# Individual suites
python validate_templates.py
python end_to_end_tests.py
python authenticated_workflow_tests.py
python admin_user_management_tests.py
```

### Database
```bash
# Open SQLite database
sqlite3 db.sqlite3

# Common queries
SELECT COUNT(*) FROM auth_user;
SELECT COUNT(*) FROM nhwds_healthworker;
SELECT COUNT(*) FROM nhwds_facility;
SELECT COUNT(*) FROM nhwds_posting;
```

---

## URL Patterns

### Public URLs
- `/` - Landing page
- `/login/` - User login
- `/password-reset/` - Password reset request

### Authenticated URLs
- `/dashboard/` - Role-based dashboard
- `/profile/` - User profile
- `/change-password/` - Change password
- `/logout/` - Logout

### Admin URLs
- `/admin/users/` - User management
- `/admin/users/<id>/edit/` - Edit user
- `/admin/users/<id>/delete/` - Delete user
- `/admin/users/<id>/reset-password/` - Reset password

### Data URLs
- `/workers/` - Health workers list
- `/workers/<id>/` - Worker detail
- `/facilities/` - Facilities list
- `/facilities/<id>/` - Facility detail
- `/postings/` - Postings list
- `/postings/<id>/` - Posting detail
- `/vacancies/` - Vacancies list
- `/analytics/` - Analytics dashboard
- `/reports/` - Reports dashboard

---

## Configuration

### Environment Variables (.env)
```bash
# Django
SECRET_KEY=your-secret-key
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

# Database
DATABASE_URL=sqlite:///db.sqlite3

# Email
EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=your-app-password
DEFAULT_FROM_EMAIL=your-email@gmail.com
```

---

## Common Tasks

### Add a New User (Admin)
1. Login as admin
2. Go to `/admin/users/`
3. Click "Add New User"
4. Fill in details and assign role
5. Save

### Reset User Password (Admin)
1. Go to `/admin/users/`
2. Find the user
3. Click "Reset Password"
4. New password sent via email

### View System Analytics
1. Login with any role
2. Go to `/analytics/`
3. View charts and reports

### Check Audit Logs
1. Login as admin
2. Go to `/audit-trail/`
3. Filter by user, action, date

---

## Troubleshooting

### Server Won't Start
```bash
# Check if port is in use
netstat -ano | findstr :8000

# Try different port
python manage.py runserver 8001
```

### Database Errors
```bash
# Reset migrations (CAUTION: loses data)
python manage.py migrate --run-syncdb

# Check database
python manage.py dbshell
```

### Template Errors
```bash
# Validate all templates
python validate_templates.py
```

### Permission Issues
- Check user role in admin
- Verify middleware is active
- Check audit logs for access attempts

---

## Next Steps

### 1. User Acceptance Testing
- [ ] Follow TESTING_GUIDE.md
- [ ] Test all 22 test cases
- [ ] Document any issues
- [ ] Gather user feedback

### 2. Before Production
- [ ] Security hardening (see SYSTEM_STATUS_REPORT.md)
- [ ] Switch to PostgreSQL
- [ ] Configure production email
- [ ] Set up HTTPS
- [ ] Configure web server
- [ ] Set up monitoring

---

## Support

### Documentation
- Full documentation in the `docs/` directory
- 200+ pages of comprehensive guides
- Test scripts with detailed comments

### Test Coverage
- 113 automated tests
- 100% pass rate
- Full system validation

### Status
- ✅ All features working
- ✅ No errors found
- ✅ Ready for UAT
- ✅ Well documented

---

## Important Notes

⚠️ **This is a development environment**
- DEBUG mode is ON
- Using SQLite database
- Security settings for development only

⚠️ **Before production deployment**
- Complete security hardening
- Switch to production database
- Configure production settings
- Set up proper infrastructure

✅ **Current status**
- Fully functional prototype
- All tests passing
- Ready for UAT
- Not yet production-ready

---

**For detailed information, see:** [SYSTEM_STATUS_REPORT.md](SYSTEM_STATUS_REPORT.md)

**Generated:** October 13, 2025
