# 🔐 NHWDS User Account Management Guide

**Date:** October 12, 2025  
**System:** National Health Worker Deployment System  
**Authentication Model:** Admin-Controlled Registration

---

## 📋 Current System Design

### Account Creation Model: **ADMIN-CONTROLLED** ✅

Your NHWDS system is currently configured with **admin-controlled user registration**. This is the **correct and recommended approach** for a government health system.

---

## 🔒 How User Accounts Work

### 1. **User Registration (Admin-Only)**

**Current Implementation:**
```python
@admin_required
def register_view(request):
    """User registration view (for admin use only)."""
```

**What This Means:**
- ✅ **Only administrators can create new user accounts**
- ✅ New users CANNOT self-register from the public landing page
- ✅ All user accounts must be approved and created by admins
- ✅ This ensures proper vetting and role assignment

### 2. **User Login (All Users)**

**All registered users can login:**
- ✅ Visit: http://127.0.0.1:8000/login/
- ✅ Enter credentials (username/password)
- ✅ Access role-appropriate dashboard

### 3. **Role-Based Dashboards**

After login, users see different dashboards based on their role:

| Role | Dashboard Access | Permissions |
|------|-----------------|-------------|
| **Admin** | Full system dashboard | All features, user management, approvals |
| **HR Officer** | HR dashboard | Create workers/facilities, postings, run matching |
| **Facility Manager** | Facility dashboard | View facilities, workers in their province |
| **Viewer** | Read-only dashboard | View reports, analytics (no editing) |

---

## 🎯 Why Admin-Controlled Registration?

This design is **CORRECT** for your government health system because:

### Security Benefits:
1. ✅ **Prevents unauthorized access** - Random people can't create accounts
2. ✅ **Proper vetting** - All users are verified before access
3. ✅ **Role assignment** - Admins assign appropriate permissions
4. ✅ **Audit trail** - Know who created each account
5. ✅ **Data protection** - Sensitive health worker data secured

### Operational Benefits:
1. ✅ **Controlled onboarding** - New staff properly trained before access
2. ✅ **Province/district assignment** - Users linked to correct jurisdiction
3. ✅ **Quality control** - Ensures only authorized MOHCC staff have access
4. ✅ **Accountability** - Clear chain of responsibility

---

## 🚀 User Account Workflow

### Step 1: Admin Creates Account

**Who:** System Administrator (MOHCC Head Office)

**How:**
1. Admin logs in with credentials
2. Navigate to: **User Management** (sidebar)
3. Click: **"Register New User"** button
4. Fill in the registration form:
   - Username (unique)
   - Email address
   - Password (will be communicated securely)
   - First name & Last name
   - **Role** (Admin/HR/Facility Manager/Viewer)
   - Province (if applicable)
   - District (if applicable)
   - Phone number
5. Submit form
6. User account created with assigned role

**Backend Action:**
```python
# User account created
user = User.objects.create(
    username='new_hr_officer',
    email='hr@province.gov.zw',
    first_name='John',
    last_name='Doe'
)

# Profile automatically created with role
UserProfile.objects.create(
    user=user,
    role='HR_OFFICER',
    province='Harare',
    district='Harare Urban'
)
```

### Step 2: Admin Communicates Credentials

**Who:** System Administrator

**How:**
- Securely communicate username and temporary password to new user
- Via official channels (email, in-person, etc.)
- Recommend immediate password change

### Step 3: New User First Login

**Who:** New User

**How:**
1. Visit: http://127.0.0.1:8000/login/
2. Enter provided username and password
3. System logs them in
4. Navigate to: **My Profile**
5. Click: **"Change Password"**
6. Set new secure password

### Step 4: User Access Dashboard

**Who:** Logged-in User

**What They See:**
- Dashboard appropriate to their role
- Sidebar menu items based on permissions
- Data filtered by their province/district (if applicable)

---

## 👥 User Roles Explained

### 1. **Admin (MOHCC Head Office)**

**Access Level:** Full System Access

**Capabilities:**
- ✅ Create/edit/delete users
- ✅ Access all provinces and districts
- ✅ Approve/reject postings
- ✅ Run matching algorithm
- ✅ Generate all reports
- ✅ View complete audit trail
- ✅ Export all data
- ✅ Manage facilities and workers (all regions)

**Dashboard Features:**
- All system metrics
- Pending postings (all regions)
- User management section
- System-wide analytics

**Example Users:**
- System Administrator
- MOHCC Director
- IT Manager

---

### 2. **HR Officer (Provincial/District Level)**

**Access Level:** Province/District Level

**Capabilities:**
- ✅ Create/edit workers in their province/district
- ✅ Create/edit facilities in their province/district
- ✅ Create posting requests
- ✅ Run matching algorithm for their region
- ✅ Generate reports for their region
- ✅ Export data for their region
- ❌ Cannot approve postings (only request)
- ❌ Cannot access other provinces (unless specified)
- ❌ Cannot manage users

**Dashboard Features:**
- Province/district metrics
- Workers in their jurisdiction
- Facilities in their jurisdiction
- Pending postings for their region

**Example Users:**
- Provincial HR Manager
- District HR Officer
- Regional HR Coordinator

**Data Filtering:**
```python
# Automatic filtering by province/district
if user.profile.role == 'HR_OFFICER':
    workers = workers.filter(province=user.profile.province)
    facilities = facilities.filter(province=user.profile.province)
```

---

### 3. **Facility Manager**

**Access Level:** Province Level (Read-Mostly)

**Capabilities:**
- ✅ View facilities in their province
- ✅ View workers in their province
- ✅ View facility performance metrics
- ✅ View vacancy information
- ✅ Generate facility reports
- ❌ Cannot create/edit workers
- ❌ Cannot create postings
- ❌ Cannot run matching
- ❌ Cannot approve postings

**Dashboard Features:**
- Facility-focused metrics
- Staff fill rates
- Vacancy tracking
- Performance indicators

**Example Users:**
- Hospital Administrators
- Health Center Directors
- Provincial Hospital Managers

---

### 4. **Viewer (Analyst/Reporter)**

**Access Level:** Read-Only System-Wide

**Capabilities:**
- ✅ View all reports
- ✅ View analytics dashboards
- ✅ View worker/facility data
- ✅ Export reports
- ❌ Cannot create/edit any data
- ❌ Cannot create postings
- ❌ Cannot run matching
- ❌ Cannot approve anything

**Dashboard Features:**
- Analytics dashboards
- Report generation
- Data export

**Example Users:**
- Data Analysts
- Policy Makers
- Monitoring & Evaluation Officers
- External Auditors (if granted)

---

## 🔧 Landing Page "Register" Button

### Current Situation:

Your landing page shows a **"Register Account"** button, but this currently requires admin authentication.

### Recommended Actions:

**Option 1: Remove Public Registration Button (RECOMMENDED)** ✅

Since your system uses admin-controlled registration, you should **remove or hide** the public register button from the landing page.

**Why?**
- Prevents confusion for users
- Aligns UI with backend security model
- Users know to contact admin for accounts

**How to implement:**
I can update the landing page to:
- Remove the "Register Account" button
- Add informational text: "Contact your system administrator for access"
- Keep only the "Access System" (Login) button

**Option 2: Keep Button with Redirect**

Keep the button but redirect to a page that says:
- "Please contact your MOHCC administrator for account registration"
- Show contact information
- Explain the approval process

**Option 3: Two-Stage Registration (Advanced)**

Implement a request system:
1. Users fill out registration request form
2. Request goes to admin queue
3. Admin reviews and approves
4. Admin creates account
5. User notified of approval

---

## 📝 Recommended Configuration

For a government health system like yours, I recommend:

### ✅ DO (Current Design is Correct):
1. **Keep admin-only registration** - Security first!
2. **Use role-based access control** - Already implemented
3. **Require strong passwords** - Already configured (8+ chars)
4. **Track all actions in audit trail** - Already working
5. **Filter data by jurisdiction** - Already implemented
6. **Require login for all features** - Already enforced

### 🔧 ADJUST:
1. **Update landing page** - Remove public register button or clarify it's admin-only
2. **Add user request form** (optional) - Let users request access
3. **Add password reset for users** - Already implemented!

### ❌ DON'T:
1. Don't allow public self-registration - Security risk!
2. Don't give all users admin rights - Role separation important
3. Don't skip the approval workflow - Audit trail critical

---

## 🚦 User Journey Examples

### Example 1: New HR Officer Gets Access

**Day 1:**
1. HR Officer hired at Masvingo Province
2. Supervisor contacts system admin
3. Admin creates account:
   - Username: `masvingo_hr`
   - Role: HR_OFFICER
   - Province: Masvingo
4. Admin sends credentials securely

**Day 2:**
1. HR Officer visits login page
2. Logs in with provided credentials
3. Sees Masvingo-specific dashboard
4. Changes password immediately
5. Starts managing Masvingo workers

**Permissions:**
- ✅ Can see Masvingo workers/facilities
- ✅ Can create posting requests
- ❌ Cannot see Harare data
- ❌ Cannot approve postings

---

### Example 2: Facility Manager Gets Access

**Day 1:**
1. Hospital Director needs system access
2. Provincial HR contacts system admin
3. Admin creates account:
   - Username: `hospital_director_harare`
   - Role: FACILITY_MANAGER
   - Province: Harare
4. Credentials sent to director

**Day 2:**
1. Director logs in
2. Sees facility-focused dashboard
3. Views hospital staff levels
4. Checks vacancy rates
5. Generates facility report

**Permissions:**
- ✅ Can view Harare facilities
- ✅ Can view staff metrics
- ❌ Cannot create workers
- ❌ Cannot approve postings

---

### Example 3: Data Analyst Gets Access

**Day 1:**
1. M&E Officer needs reporting access
2. Department head requests account
3. Admin creates account:
   - Username: `analyst_mohcc`
   - Role: VIEWER
4. Credentials provided

**Day 2:**
1. Analyst logs in
2. Sees analytics dashboard
3. Generates NHWA reports
4. Exports CSV data
5. Creates presentations

**Permissions:**
- ✅ Can view all data (read-only)
- ✅ Can generate reports
- ✅ Can export data
- ❌ Cannot edit anything

---

## 🔍 How to Manage Users

### Admin Dashboard - User Management

**Access:** Login as admin → Sidebar → "User Management"

**Features Available:**

1. **View All Users**
   - List of all system users
   - Filter by role
   - Search by name/username
   - See last login dates

2. **Create New User**
   - Click "Register New User"
   - Fill registration form
   - Assign role and jurisdiction
   - Set initial password

3. **Edit User**
   - Click edit icon next to user
   - Update role/permissions
   - Change province/district
   - Activate/deactivate account

4. **Reset User Password**
   - Click reset password
   - Set new temporary password
   - User forced to change on next login

5. **Delete User**
   - Click delete icon
   - Confirm deletion
   - User account removed
   - Audit trail entry created

---

## 🔐 Security Best Practices

### For Administrators:

1. **Strong Passwords**
   - Minimum 8 characters
   - Mix of letters, numbers, symbols
   - Change regularly

2. **Limited Admin Accounts**
   - Only 2-3 people should have admin role
   - Document who has admin access
   - Review admin list quarterly

3. **Role Assignment**
   - Give minimum necessary permissions
   - Review user roles regularly
   - Remove access for transferred staff

4. **Audit Review**
   - Check audit trail weekly
   - Look for suspicious activity
   - Document any issues

5. **User Offboarding**
   - Deactivate accounts when staff leave
   - Don't delete immediately (preserve audit trail)
   - Transfer ownership of their data

### For All Users:

1. **Password Security**
   - Change default password immediately
   - Don't share passwords
   - Use unique password for NHWDS

2. **Session Management**
   - Logout when done
   - Don't leave computer unattended while logged in
   - Sessions expire after 12 hours

3. **Data Access**
   - Only access data needed for job
   - Don't export data unnecessarily
   - Protect downloaded CSVs

---

## ❓ FAQ

### Q: Can users create their own accounts?
**A:** No. Only administrators can create user accounts. This is intentional for security and control.

### Q: Why can't users self-register?
**A:** Government health systems contain sensitive data. Admin-controlled registration ensures:
- Proper vetting of users
- Correct role assignment
- Security compliance
- Audit trail of who authorized access

### Q: What if someone needs urgent access?
**A:** Contact your system administrator. They can create accounts quickly (< 5 minutes).

### Q: Can users change their own role?
**A:** No. Only admins can change user roles. This prevents privilege escalation.

### Q: Can I see data from other provinces?
**A:** Only if you're an Admin or Viewer. HR Officers and Facility Managers are restricted to their assigned province/district.

### Q: What happens if I forget my password?
**A:** Use the "Forgot Password" link on the login page. If your email is configured, you'll receive a reset link. Otherwise, contact admin.

### Q: Can I have multiple roles?
**A:** No. Each user has one primary role. If you need different permissions, contact admin to adjust your role.

### Q: How long do user accounts stay active?
**A:** Accounts remain active until deactivated by admin. No automatic expiration (but sessions expire after 12 hours).

---

## 🛠️ Recommended Landing Page Update

I recommend updating the landing page to clarify the registration process:

### Current:
```html
<a href="{% url 'register' %}" class="btn btn-outline-light btn-hero">
    <i class="bi bi-person-plus"></i> Register Account
</a>
```

### Recommended Option 1 (Remove Button):
```html
<!-- Only show login button -->
<a href="{% url 'login' %}" class="btn btn-light btn-hero">
    <i class="bi bi-box-arrow-in-right"></i> Access System
</a>

<!-- Add info text -->
<p class="mt-3 text-white">
    <small>
        <i class="bi bi-info-circle"></i> 
        Need access? Contact your system administrator
    </small>
</p>
```

### Recommended Option 2 (Add Info Box):
Keep both buttons but add clarification:
```html
<div class="alert alert-info mt-3">
    <strong>Note:</strong> Account registration requires administrator approval.
    Click "Register Account" to submit an access request.
</div>
```

**Would you like me to implement one of these changes?**

---

## 📊 Summary

### Current System Design: ✅ CORRECT

Your NHWDS system is properly configured with:
- ✅ Admin-controlled user registration
- ✅ Role-based access control (4 roles)
- ✅ Jurisdiction-based data filtering
- ✅ Secure authentication
- ✅ Comprehensive audit trail

### How It Works:

1. **Account Creation:** Admin-only
2. **User Login:** All registered users
3. **Dashboard Access:** Role-based
4. **Data Filtering:** Province/district level (for HR & Facility Managers)
5. **Permissions:** Strictly enforced

### Recommendation:

**Keep the current admin-controlled model** - it's the correct approach for a government health system. Consider updating the landing page to clarify that registration requires admin approval.

---

## 🎯 Action Items

**For You:**

1. ✅ **Confirm design is acceptable** - Admin-controlled registration
2. 🔧 **Decide on landing page** - Remove button or add clarification?
3. 📋 **Document user request process** - How staff request access
4. 👥 **Identify initial admins** - Who will create accounts?

**Optional Enhancements:**

1. Create "Request Access" form (users submit requests)
2. Add email notifications when accounts created
3. Add password complexity requirements display
4. Create user onboarding documentation

---

**Would you like me to:**
1. Update the landing page to remove/clarify the register button?
2. Create an "Access Request" form for potential users?
3. Generate user documentation for the current workflow?
4. Something else?

Let me know how you'd like to proceed! 🚀

