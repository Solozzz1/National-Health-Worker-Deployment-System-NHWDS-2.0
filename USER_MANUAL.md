# National Health Worker Deployment System (NHWDS)
## User Manual

**Version:** 1.0  
**Date:** 2025  
**Ministry of Health and Child Care, Zimbabwe**

---

## Table of Contents
1. [Introduction](#introduction)
2. [Getting Started](#getting-started)
3. [System Features](#system-features)
4. [User Roles and Permissions](#user-roles-and-permissions)
5. [Common Tasks](#common-tasks)
6. [Troubleshooting](#troubleshooting)

---

## 1. Introduction

The National Health Worker Deployment System (NHWDS) is a web-based platform designed to streamline and automate the deployment, posting, and transfer of health workers across Zimbabwe. The system provides transparent, rules-based matching of health workers to vacant positions, automated workflow orchestration, and comprehensive reporting aligned with National Health Workforce Accounts (NHWA) standards.

### Key Benefits
- **Efficiency**: Automated workflows reduce deployment time from 8-12 weeks to 5-7 days
- **Transparency**: Clear matching algorithms and audit trails ensure accountability
- **Equity**: Rules-based deployment prioritizes underserved areas
- **Reporting**: NHWA-compliant dashboards and exportable reports for evidence-based decision-making

---

## 2. Getting Started

### 2.1 Accessing the System

1. Open your web browser and navigate to the NHWDS URL provided by your system administrator
2. The landing page will display the system welcome screen
3. Click the **"Login"** button to access the system

### 2.2 User Login

1. Enter your **Username** and **Password** in the login form
2. Click **"Sign In"** to authenticate
3. Upon successful login, you will be redirected to your role-based dashboard

**Note**: If you have forgotten your password, click **"Forgot Password?"** to reset it via email.

![Figure 1: System Login Page](screenshots/login_page.png)
*Figure 1: System Login Page - Enter your credentials to access the NHWDS*

### 2.3 Dashboard Overview

After logging in, you will see your personalized dashboard displaying:
- **Key Metrics**: Total health workers, active deployments, pending requests
- **Quick Navigation**: Shortcuts to frequently used features
- **Recent Activity**: Latest system activities relevant to your role
- **Pending Tasks**: Actions requiring your attention

![Figure 2: System Dashboard](screenshots/dashboard.png)
*Figure 2: System Dashboard - Overview of key metrics and quick navigation for daily operations*

---

## 3. System Features

### 3.1 Health Worker Management

The Health Worker Management module allows you to:
- Register new health workers with personal and professional details
- View and update health worker profiles
- Track qualifications, experience, and career history
- Manage transfer requests and deployment history

**Access**: Navigate to **Health Workers** → **Worker List** from the main menu

### 3.2 Vacancy Management

The Vacancy Management module enables:
- Creating new vacancy postings
- Viewing open positions with filtering options
- Matching candidates to vacancies using the automated matching engine
- Tracking vacancy status (Open, Filled, Cancelled)

**Access**: Navigate to **Vacancies** → **Vacancy List** from the main menu

![Figure 3: Vacancy Management Interface](screenshots/vacancy_management.png)
*Figure 3: Vacancy Management - Listing of open positions with status and facility context*

### 3.3 Deployment Operations

The Deployment Operations module supports:
- Creating new posting requests
- Processing transfer requests
- Automated workflow approval (District → Province → National)
- Real-time status tracking of deployment requests
- Viewing deployment history

**Access**: Navigate to **Deployment** → **Postings** from the main menu

### 3.4 Matching Engine

The Rules-Based Matching Engine automatically ranks health worker candidates for vacant positions using weighted criteria:
- **Qualifications**: 40% weight
- **Experience**: 25% weight
- **Hardship Preference**: 20% weight
- **Equity**: 15% weight

**Features**:
- Transparent scoring algorithm visible to authorized users
- Match reports displaying rationale for each recommendation
- 95% accuracy in qualification-requirement alignment

**Access**: When viewing a vacancy, click **"Match Candidates"** to see ranked recommendations

### 3.5 Reports and Analytics

The Reports and Analytics module provides:
- **Real-time Dashboards**: Workforce distribution metrics, vacancy rates, time-to-fill statistics
- **NHWA-Aligned Reports**: Standardized reports formatted according to NHWA standards
- **Export Options**: Download reports in PDF, Excel, or CSV formats
- **Custom Analytics**: Filterable data views by province, district, facility type, and time period

**Access**: Navigate to **Reports** → **Analytics Dashboard** from the main menu

![Figure 4: Analytics Dashboard](screenshots/analytics_dashboard.png)
*Figure 4: Analytics Dashboard - Real-time insights supporting evidence-based workforce planning*

![Figure 5: Reports Module](screenshots/reports_module.png)
*Figure 5: Reports Module - Generation of standardized reports aligned to NHWA and stakeholder needs*

---

## 4. User Roles and Permissions

The NHWDS implements role-based access control with the following user categories:

| Role | Access Level | Key Permissions |
|------|--------------|------------------|
| **Administrator** | Full System Access | All features including user management, system configuration, and audit logs |
| **HR Manager** | Provincial/District Level | Deployment processing, profile management, reporting within assigned scope |
| **Provincial/District Officer** | Local Management | Request submission, local facility management, local reporting |
| **Health Worker** | Self-Service Portal | Personal profile viewing, application submission, status tracking |

**Note**: Permission changes are logged in the audit trail and visible through the user management dashboard.

---

## 5. Common Tasks

### 5.1 Creating a Vacancy

1. Navigate to **Vacancies** → **Create Vacancy**
2. Fill in the vacancy details:
   - Position title and type
   - Required qualifications and experience
   - Facility and location
   - Hardship index (if applicable)
   - Deadline for applications
3. Click **"Save"** to create the vacancy
4. The system will automatically notify eligible candidates

### 5.2 Matching Candidates to a Vacancy

1. Navigate to **Vacancies** → **Vacancy List**
2. Select the vacancy you want to fill
3. Click **"Match Candidates"**
4. Review the ranked candidate list showing:
   - Total matching score
   - Breakdown of scoring criteria
   - Candidate qualifications and experience
5. Select the best-matched candidate and click **"Assign to Vacancy"**

### 5.3 Submitting a Transfer Request

1. Navigate to **Deployment** → **Transfer Requests**
2. Click **"New Transfer Request"**
3. Fill in the transfer details:
   - Current facility
   - Target facility
   - Justification for transfer
   - Supporting documents (if required)
4. Click **"Submit"**
5. Track the request status through the approval workflow (District → Province → National)

### 5.4 Generating Reports

1. Navigate to **Reports** → **Analytics Dashboard**
2. Select the report type:
   - Workforce Distribution
   - Vacancy Analysis
   - NHWA Indicators
   - Quarterly Reports
3. Apply filters (date range, province, district, facility type)
4. Click **"Generate Report"**
5. Download the report in your preferred format (PDF, Excel, CSV)

### 5.5 Viewing Audit Trail

1. Navigate to **System Administration** → **Audit Logs** (Administrator only)
2. Use the search and filter options to find specific activities:
   - User actions
   - System decisions
   - Data modifications
   - Access events
3. View detailed audit records showing:
   - User who performed the action
   - Timestamp
   - Action type
   - Affected records
   - IP address and session information

---

## 6. Troubleshooting

### Common Issues and Solutions

**Problem**: Cannot log in to the system  
**Solution**: 
- Verify your username and password are correct
- Use the "Forgot Password?" link to reset your password
- Contact your system administrator if issues persist

**Problem**: Cannot see certain menu items or features  
**Solution**: 
- Your role may not have permission to access that feature
- Contact your system administrator to verify your role and permissions

**Problem**: Matching engine not showing candidates  
**Solution**:
- Verify the vacancy has complete information (qualifications, location, etc.)
- Ensure there are active health workers with matching qualifications in the system
- Check that candidates meet minimum requirements

**Problem**: Reports not generating  
**Solution**:
- Ensure you have selected appropriate filters and date ranges
- Verify you have sufficient data in the system for the selected period
- Try refreshing the page and generating the report again

**Problem**: Slow system performance  
**Solution**:
- Clear your browser cache and cookies
- Close unnecessary browser tabs
- Check your internet connection
- Contact system administrator if the issue persists

---

## Support and Contact

For technical support or questions about using the NHWDS:

- **Email**: nhwds.support@mohcc.gov.zw
- **Phone**: Contact your system administrator
- **Help Documentation**: Access the Help menu within the system for additional resources

---

## Appendix: Keyboard Shortcuts

| Shortcut | Action |
|----------|--------|
| `Ctrl + S` | Save current form |
| `Ctrl + F` | Search/filter |
| `Esc` | Close dialog/cancel action |
| `Ctrl + P` | Print current page/report |

---

**Document Version**: 1.0  
**Last Updated**: 2025  
**Ministry of Health and Child Care, Zimbabwe**

---

*This user manual is designed to help users navigate and effectively use the NHWDS. For detailed technical documentation, please refer to the system design documentation.*

