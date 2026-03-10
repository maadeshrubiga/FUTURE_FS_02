# CRM System Specification

## 1. Project Overview

**Project Name:** LeadFlow CRM  
**Type:** Full-stack Web Application  
**Core Functionality:** A simple CRM system for managing leads from website contact forms with status tracking, notes, and secure admin access  
**Target Users:** Business owners and administrators

## 2. Technology Stack

- **Backend:** Python with Flask
- **Database:** SQLite (built-in, no setup required)
- **Frontend:** HTML, CSS, Vanilla JavaScript
- **Authentication:** Session-based with password hashing

## 3. UI/UX Specification

### Layout Structure

**Login Page:**
- Centered card with login form
- Logo/brand name at top
- Email and password fields
- Login button

**Dashboard (Admin Panel):**
- Fixed sidebar navigation (240px width)
- Main content area with header
- Responsive: sidebar collapses on mobile

### Visual Design

**Color Palette:**
- Primary: `#1a1a2e` (Deep navy)
- Secondary: `#16213e` (Dark blue)
- Accent: `#e94560` (Coral red)
- Success: `#00d9a5` (Mint green)
- Warning: `#ffc107` (Amber)
- Background: `#0f0f1a` (Near black)
- Card Background: `#1f1f3a` (Dark purple-gray)
- Text Primary: `#ffffff`
- Text Secondary: `#a0a0b0`
- Border: `#2a2a4a`

**Typography:**
- Headings: 'Outfit', sans-serif (Google Fonts)
- Body: 'DM Sans', sans-serif (Google Fonts)
- Font sizes: H1: 28px, H2: 22px, H3: 18px, Body: 14px

**Spacing:**
- Base unit: 8px
- Card padding: 24px
- Section gaps: 24px

**Visual Effects:**
- Card shadows: `0 4px 20px rgba(0, 0, 0, 0.3)`
- Hover transitions: 0.3s ease
- Subtle gradient overlays on cards
- Smooth page transitions

### Components

**Sidebar:**
- Logo/brand at top
- Navigation links with icons
- User info at bottom
- Active state: accent color highlight

**Lead Cards:**
- Name, email, source displayed
- Status badge (color-coded)
- Created date
- Quick action buttons (view, edit status)

**Status Badges:**
- New: `#e94560` (Coral)
- Contacted: `#ffc107` (Amber)
- Converted: `#00d9a5` (Mint)

**Notes Section:**
- Timeline view of notes
- Add note form
- Timestamp for each note

**Modal:**
- Centered overlay
- Lead details and edit form
- Notes section
- Close button

## 4. Functionality Specification

### Core Features

**Authentication:**
- Login with email/password
- Session-based authentication
- Logout functionality
- Protected routes (redirect to login if not authenticated)

**Lead Management:**
- View all leads in list/grid format
- Filter leads by status
- Search leads by name or email
- Add new lead (simulating website form submission)
- Edit lead details
- Delete lead

**Status Management:**
- Three statuses: New, Contacted, Converted
- One-click status update
- Status change history tracked

**Notes System:**
- Add follow-up notes to any lead
- View note history
- Notes include timestamp and content

### API Endpoints

```
POST /api/auth/login
POST /api/auth/logout
GET  /api/auth/check

GET    /api/leads
GET    /api/leads/<id>
POST   /api/leads
PUT    /api/leads/<id>
DELETE /api/leads/<id>

PUT    /api/leads/<id>/status
POST   /api/leads/<id>/notes
GET    /api/leads/<id>/notes
```

### Database Schema

**users table:**
- id (INTEGER PRIMARY KEY)
- email (TEXT UNIQUE)
- password_hash (TEXT)
- name (TEXT)
- created_at (DATETIME)

**leads table:**
- id (INTEGER PRIMARY KEY)
- name (TEXT)
- email (TEXT)
- phone (TEXT)
- source (TEXT) - e.g., "Website Contact Form"
- status (TEXT) - "new", "contacted", "converted"
- notes (TEXT)
- created_at (DATETIME)
- updated_at (DATETIME)

**lead_notes table:**
- id (INTEGER PRIMARY KEY)
- lead_id (INTEGER FOREIGN KEY)
- content (TEXT)
- created_at (DATETIME)

## 5. Default Admin Account

- Email: admin@leadflow.com
- Password: admin123

## 6. File Structure

```
crm-system/
├── app.py              # Main Flask application
├── database.py         # Database initialization
├── requirements.txt    # Python dependencies
├── static/
│   ├── css/
│   │   └── styles.css  # Main stylesheet
│   └── js/
│       └── app.js      # Frontend JavaScript
└── templates/
    ├── login.html      # Login page
    └── dashboard.html  # Main dashboard
```

## 7. Acceptance Criteria

1. ✅ User can log in with admin credentials
2. ✅ Dashboard displays all leads with name, email, source, status
3. ✅ User can filter leads by status
4. ✅ User can search leads by name or email
5. ✅ User can click on a lead to view details
6. ✅ User can update lead status with one click
7. ✅ User can add follow-up notes to any lead
8. ✅ User can add new leads (simulating form submission)
9. ✅ User can delete leads
10. ✅ User can log out
11. ✅ Unauthenticated users are redirected to login
12. ✅ Responsive design works on mobile devices
