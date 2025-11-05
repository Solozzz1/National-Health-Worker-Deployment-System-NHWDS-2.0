# National Health Worker Deployment System (NHWDS) 2.0

## Overview
NHWDS is a Django-based platform that helps Zimbabwe’s Ministry of Health and Child Care match health workers to vacancies, optimize deployment decisions, monitor workforce distribution, and generate professional reports.

## Core Objectives
- Match health workers to vacancies using an evidence-based scoring algorithm
- Optimize equitable distribution across provinces and facility types
- Manage workers, facilities, vacancies, postings, and approvals end‑to‑end
- Provide worker self-service portal for preferences and posting history (v2.0)
- Generate decision-ready reports in PDF and Excel formats
- Maintain full auditability and role-based access control

## Tech Stack
- Python 3.11+ (tested with 3.12)
- Django 4.2
- PostgreSQL 13+
- Redis (optional, for async tasks/Celery queued emails)
- WeasyPrint (PDF generation)
- OpenPyXL (Excel export)

## Prerequisites
- Python 3.11+ and pip
- PostgreSQL installed and running
- Redis (optional) if you plan to run Celery for background tasks
- Git (optional)

## Quick Start (Development)
1) Clone and enter the project directory
```bash
git clone <your-repo-url>
cd yemurai
```

2) Create and activate a virtual environment
```bash
python -m venv .venv
# Windows PowerShell
. .venv\Scripts\Activate.ps1
# or cmd
.venv\Scripts\activate
```

3) Install dependencies
```bash
pip install -r requirements.txt
```

4) Create a .env file in the project root
All configuration must be provided via .env.
```bash
copy NUL .env  # Windows
```
Put the following keys (adjust values for your environment):
```
# Core
SECRET_KEY=change-me
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

# Database (PostgreSQL only)
DB_NAME=nhwds_db
DB_USER=postgres
DB_PASSWORD=postgres
DB_HOST=localhost
DB_PORT=5432

# Email (dev defaults to console backend)
EMAIL_BACKEND=django.core.mail.backends.console.EmailBackend
DEFAULT_FROM_EMAIL=nhwds@mohcc.gov.zw
```

5) Configure PostgreSQL in settings
- Open `nhwds_project/settings.py`
- Enable the PostgreSQL block and disable the SQLite block.
- Do not commit secrets. Keep all values in `.env`.

6) Create the database and run migrations
```bash
# Ensure the DB exists in Postgres, then:
python manage.py migrate
python manage.py createsuperuser
```

7) Run the development server
```bash
python manage.py runserver
```
Access the app at http://127.0.0.1:8000/

## WeasyPrint (PDF) on Windows
WeasyPrint requires native libraries (Pango, GDK-PixBuf, Cairo). If these are missing you’ll see errors like `cannot load library 'gobject-2.0-0'`.
- Follow the official Windows installation guidance:
  - Installation: `https://doc.courtbouillon.org/weasyprint/stable/first_steps.html#installation`
  - Troubleshooting: `https://doc.courtbouillon.org/weasyprint/stable/first_steps.html#troubleshooting`
- Until installed, avoid the PDF export routes under `reports/*/pdf`.

Note: We keep code changes non-destructive. If PDF dependencies aren’t present, plan to install the native libs rather than removing PDF features.

## Running Tests
```bash
# Django tests
python manage.py test

# Optional helper scripts
python run_all_tests.py
python test_endpoints.py
python end_to_end_tests.py
```

## Common Management Commands
```bash
# Create initial admin
python manage.py createsuperuser

# Load sample data (if provided)
python manage.py load_sample_data

# Generate CSV exports (from UI routes)
```

## Key App Areas
- App code: `nhwds/`
- Project config: `nhwds_project/`
- Templates: `nhwds/templates/`
- Static assets: `static/`

## Environment & Configuration
- Use a single `settings.py` (already provided under `nhwds_project/`).
- All sensitive or mutable config must be set via `.env`.
- Keep development configuration lightweight and flexible.

## Roles & Features (high level)
- Workers: preferences, dashboard, posting history
- HR Officers: manage vacancies, run matching
- Facility Managers: view facility staffing, submit requests
- Administrators: user management, approvals, national reports
- Analysts/Viewers: analytics, data exports

## Notes & Constraints
- Database: PostgreSQL only (configure via `.env` and enable in settings)
- Avoid production/deployment instructions here; focus on dev setup
- Non-destructive edits policy: prefer additions/flags over deletions

## Troubleshooting
- PDF dependencies missing: install WeasyPrint native libs (see links above)
- Database connection errors: verify `.env` DB_ variables and that Postgres is running
- Static files in dev: served automatically with `runserver` when `DEBUG=True`

---
For detailed system behavior and workflows, see `SYSTEM_FUNCTIONALITY_GUIDE.md`.


