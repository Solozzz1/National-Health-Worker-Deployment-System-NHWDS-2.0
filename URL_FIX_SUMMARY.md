# User Management URL Fix

## Issue
The user management page was returning a 404 error when accessed at `/admin/users/` because it was conflicting with Django's built-in admin panel at `/admin/`.

## Root Cause
Django's admin has a catch-all pattern `admin/ (?P<url>.*)$` that catches all URLs starting with `/admin/`, including `/admin/users/`. This prevented our custom user management URLs from being accessible.

## Solution
Changed the user management URLs from `/admin/users/` to `/user-management/` to avoid conflict with Django's admin panel.

## Changes Made

### File: `nhwds/urls.py` (Lines 26-30)

**Before:**
```python
# Admin User Management
path('admin/users/', views.user_management, name='user_management'),
path('admin/users/<int:user_id>/edit/', views.user_edit, name='user_edit'),
path('admin/users/<int:user_id>/delete/', views.user_delete, name='user_delete'),
path('admin/users/<int:user_id>/reset-password/', views.user_reset_password, name='user_reset_password'),
```

**After:**
```python
# Admin User Management
path('user-management/', views.user_management, name='user_management'),
path('user-management/<int:user_id>/edit/', views.user_edit, name='user_edit'),
path('user-management/<int:user_id>/delete/', views.user_delete, name='user_delete'),
path('user-management/<int:user_id>/reset-password/', views.user_reset_password, name='user_reset_password'),
```

## New URLs

| Feature | Old URL | New URL | Status |
|---------|---------|---------|--------|
| User Management List | ❌ `/admin/users/` | ✅ `/user-management/` | Working |
| Edit User | ❌ `/admin/users/1/edit/` | ✅ `/user-management/1/edit/` | Working |
| Delete User | ❌ `/admin/users/1/delete/` | ✅ `/user-management/1/delete/` | Working |
| Reset Password | ❌ `/admin/users/1/reset-password/` | ✅ `/user-management/1/reset-password/` | Working |

## Template Updates

**No template changes required!**

The templates use Django's URL template tag `{% url 'user_management' %}` which automatically resolves to the correct URL based on the URL name, not the path. This means:

- Sidebar links work automatically
- All breadcrumbs work automatically
- All internal links work automatically

## Testing

### Verify URL Resolution
```bash
python manage.py shell -c "from django.urls import reverse; print(reverse('user_management'))"
# Output: /user-management/
```

### Access the Page
```
http://127.0.0.1:8000/user-management/
```

## Django Admin vs Custom User Management

| Feature | Django Admin (`/admin/`) | Custom User Management (`/user-management/`) |
|---------|--------------------------|---------------------------------------------|
| Purpose | Django's built-in admin interface | Custom NHWDS user management |
| Access | Superusers only | Admin role users |
| Features | Default Django models | Custom statistics, filtering, role management |
| URL Pattern | `/admin/` | `/user-management/` |

### When to Use Which

**Django Admin (`/admin/`):**
- Quick database inspection
- Superuser model management
- Testing data creation
- Default Django functionality

**Custom User Management (`/user-management/`):**
- Production user management
- Statistics dashboard
- Advanced filtering
- Role-based management
- Better UI/UX for NHWDS

## Sidebar Menu

The sidebar automatically shows the "User Management" link when:
1. User is authenticated
2. User has ADMIN role
3. `can_create_users` permission is True

```html
{% if can_create_users %}
<li class="nav-item">
    <a class="nav-link" href="{% url 'user_management' %}">
        <i class="bi bi-people-fill"></i> User Management
    </a>
</li>
{% endif %}
```

## Access Control

Only users with `ADMIN` role can access user management:

```python
@admin_required
def user_management(request):
    # View logic
```

The `@admin_required` decorator checks:
1. User is authenticated
2. User has a profile
3. User's profile role is 'ADMIN'

## Summary

✅ **Issue Fixed:** URLs no longer conflict with Django admin
✅ **New URL:** `/user-management/` (clean and descriptive)
✅ **Templates:** No changes needed (using URL names)
✅ **Permissions:** Admin-only access maintained
✅ **Functionality:** All features working as expected

**Test the page at:** http://127.0.0.1:8000/user-management/

---

**Fixed Date:** October 18, 2025
**Status:** ✅ RESOLVED
