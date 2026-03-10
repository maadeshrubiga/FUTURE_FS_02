# LeadFlow CRM

view in the below link:
https://drive.google.com/file/d/1x02vK9JFqEGEl74GF_15vJbWzG5Gh9X4/view?usp=sharing 
or
view it in dropbox:
1.sign in with your account
2.click this link:https://www.dropbox.com/scl/fi/3dgrptgvfnfaxh0awgbyt/future-video.mp4?rlkey=m4kkx400o7ikj4wjvl5lazlan&st=w7z9icyh&dl=0

A simple yet functional CRM system for managing leads from website contact forms with status tracking, notes, and secure admin access.

## Features

- **Lead Management**: View, add, edit, and delete leads
- **Status Tracking**: Track leads through stages (New → Contacted → Converted)
- **Follow-up Notes**: Add and view notes for each lead
- **Search & Filter**: Search leads by name/email, filter by status
- **Secure Admin Panel**: Session-based authentication

## Project Structure

```
crm-system/
├── app.py              # Main Flask application
├── database.py         # Database initialization
├── requirements.txt    # Python dependencies
├── README.md          # This file
├── SPEC.md            # Detailed specification
├── static/
│   ├── css/
│   │   └── styles.css  # Main stylesheet
│   └── js/
│       └── app.js      # Frontend JavaScript
└── templates/
    ├── login.html      # Login page
    └── dashboard.html  # Main dashboard
```

## Quick Start

### Prerequisites
- Python 3.8+

### Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Run the application:
```bash
python app.py
```
3. cd FUTURE_FS_02 && python app.py

4. Open browser to: http://127.0.0.1:5000

### Default Login
- **Email**: admin@leadflow.com
- **Password**: admin123

## API Endpoints

### Authentication
- `POST /api/auth/login` - Login
- `POST /api/auth/logout` - Logout
- `GET /api/auth/check` - Check authentication

### Leads
- `GET /api/leads` - Get all leads (supports ?status=&search=)
- `GET /api/leads/<id>` - Get single lead with notes
- `POST /api/leads` - Create new lead
- `PUT /api/leads/<id>` - Update lead
- `DELETE /api/leads/<id>` - Delete lead
- `PUT /api/leads/<id>/status` - Update lead status

### Notes
- `GET /api/leads/<id>/notes` - Get notes for lead
- `POST /api/leads/<id>/notes` - Add note to lead

## Database

The application uses SQLite. The database is automatically initialized on first run with:
- Default admin user
- 5 sample leads
- Sample notes

## Tech Stack

- **Backend**: Flask (Python)
- **Database**: SQLite
- **Frontend**: HTML, CSS, Vanilla JavaScript
- **Authentication**: Session-based with password hashing


