# NHWDS 2.0 - QUICK START GUIDE
## Get Your Enhanced System Running Fast

This is a condensed version of UPGRADE_INSTRUCTIONS.md. For complete details, see that document.

---

## OVERVIEW

Transform your NHWDS from good to great in these steps:
1. Install new dependencies (3 min)
2. Run database migrations (2 min)
3. Add view functions (copy/paste provided code)
4. Configure URLs (copy/paste provided code)
5. Create templates (copy provided examples)
6. Test functionality

**Estimated Time: 30-60 minutes**

---

## PREREQUISITES

- Existing NHWDS installation
- Python 3.10+
- Admin access
- Text editor

---

## STEP 1: BACKUP (CRITICAL!)

```bash
cd "c:\Users\SolTech Hub\Desktop\2025\pending projects\yemurai"

# Backup database
python manage.py dumpdata > backup.json

# Or if using SQLite
copy db.sqlite3 db.sqlite3.backup
```

---

## STEP 2: INSTALL DEPENDENCIES

```bash
pip install -r requirements.txt
```

New packages: WeasyPrint, openpyxl, celery, redis, python-dateutil

---

## STEP 3: RUN MIGRATIONS

```bash
python manage.py makemigrations
python manage.py migrate
```

This adds new fields to HealthWorker model and WORKER role to UserProfile.

---

## STEP 4: IMPLEMENTATION CHECKLIST

The following code files need to be added/modified. See **UPGRADE_INSTRUCTIONS.md** for complete code:

### Files Already Created (No action needed):
- ✅ `nhwds/models.py` - Updated
- ✅ `nhwds/utils/matching_engine.py` - Enhanced
- ✅ `nhwds/utils/pdf_export.py` - Created
- ✅ `nhwds/utils/excel_export.py` - Created
- ✅ `requirements.txt` - Updated

### Files YOU Need to Modify:

#### A. Add Views (`nhwds/views.py`)
Add these functions at the end of the file:
- `quarterly_report_pdf()`
- `vacancy_analysis_pdf()`
- `workforce_distribution_pdf()`
- `nhwa_indicators_pdf()`
- `quarterly_report_excel()`
- `vacancy_analysis_excel()`
- `workforce_distribution_excel()`
- `nhwa_indicators_excel()`
- `worker_portal()`
- `worker_preferences_update()`
- `audit_trail_export_csv()`

**Full code provided in UPGRADE_INSTRUCTIONS.md Step 6**

#### B. Add URL Patterns (`nhwds_project/urls.py` or `nhwds/urls.py`)
Add 11 new URL patterns

**Full code provided in UPGRADE_INSTRUCTIONS.md Step 7**

#### C. Create Templates

**New directories needed:**
```
nhwds/templates/nhwds/reports/pdf/
nhwds/templates/nhwds/worker_portal/
```

**New template files needed:**
- `pdf/quarterly.html`
- `pdf/vacancy_analysis.html`
- `pdf/workforce_distribution.html`
- `pdf/nhwa_indicators.html`
- `worker_portal/dashboard.html`
- `worker_portal/preferences.html`

**Templates to modify:**
- Update 4 report templates (add export buttons)
- Update matching results template (add score breakdown)
- Update audit trail template (add filters and export button)
- Update base navigation (add worker portal links)

**Full template code provided in UPGRADE_INSTRUCTIONS.md Steps 5 & 8**

---

## STEP 5: VERIFY INSTALLATION

```bash
python manage.py runserver
```

### Test These Features:

1. **PDF Export:**
   - Go to any report
   - Click "Download PDF" button
   - Verify PDF downloads

2. **Excel Export:**
   - Go to any report
   - Click "Download Excel" button
   - Verify Excel file opens

3. **Enhanced Matching:**
   - Run matching algorithm
   - Check that scores use new formula
   - Verify detailed breakdown displays

4. **Worker Portal:**
   - Create worker account
   - Login as worker
   - Access `/worker/portal/`
   - Update preferences

5. **Audit Export:**
   - Go to `/audit/`
   - Filter by date range
   - Click "Export CSV"

---

## QUICK REFERENCE

### What Changed:

| Component | Change | Impact |
|-----------|--------|--------|
| **UserProfile** | Added WORKER role | Workers can now login |
| **HealthWorker** | Added 5 new fields | Preferences captured |
| **Matching Algorithm** | Updated weights | 40-25-20-15 formula |
| **Exports** | Added PDF/Excel | Professional reports |
| **Audit** | Added CSV export | Better compliance |

### New Files Created:
- `nhwds/utils/pdf_export.py`
- `nhwds/utils/excel_export.py`
- `EVALUATION_REPORT.md`
- `UPGRADE_INSTRUCTIONS.md`
- `TRANSFORMATION_SUMMARY.md`
- `QUICK_START.md` (this file)

### New Features Available:
1. Worker self-service portal
2. PDF report export
3. Excel report export
4. Enhanced matching with preferences
5. Score component breakdown
6. Audit trail CSV export
7. Date-filtered audit logs

---

## COMMON ISSUES

### "Module not found" errors:
```bash
pip install -r requirements.txt --force-reinstall
```

### Migration errors:
```bash
python manage.py migrate --run-syncdb
```

### Template not found:
- Check directory structure exactly matches instructions
- Ensure templates are in correct folders

### PDF generation fails (Windows):
- Install GTK+ runtime from https://github.com/tschoonj/GTK-for-Windows-Runtime-Environment-Installer

### PDF generation fails (Linux):
```bash
sudo apt-get install libpango-1.0-0 libpangocairo-1.0-0
```

---

## NEXT STEPS

After basic installation:

1. Create worker accounts for health workers
2. Train users on new features
3. Test with real data
4. Monitor matching score changes
5. Gather feedback

For production deployment, see UPGRADE_INSTRUCTIONS.md Step 12.

---

## DOCUMENTATION MAP

- **[QUICK_START.md](QUICK_START.md)** - This file (fast setup)
- **[UPGRADE_INSTRUCTIONS.md](UPGRADE_INSTRUCTIONS.md)** - Complete step-by-step guide
- **[TRANSFORMATION_SUMMARY.md](TRANSFORMATION_SUMMARY.md)** - What changed and why
- **[EVALUATION_REPORT.md](EVALUATION_REPORT.md)** - Full system evaluation

---

## GETTING HELP

Review these documents in order:
1. Start with this QUICK_START.md
2. For detailed code, see UPGRADE_INSTRUCTIONS.md
3. For understanding changes, see TRANSFORMATION_SUMMARY.md
4. For system overview, see EVALUATION_REPORT.md

---

**Ready to upgrade? Follow the steps above and refer to UPGRADE_INSTRUCTIONS.md for complete code examples!**
