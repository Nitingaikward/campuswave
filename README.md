# CampusConnect – Smart Student Registration & Campus Directory System

**Minor Project 5** | Full-Stack Python Flask Web Application

CampusConnect is a modern, full-stack student management and campus directory web application built with **Python Flask**, **Jinja2**, **Bootstrap 5**, **Chart.js**, and persistent **JSON storage**. Designed with an executive dark-mode SaaS dashboard interface, it streamlines student registration, enforces dual-layer validation and duplicate prevention, generates unique sequential registration IDs (`CC-1001`, `CC-1002`, …), and provides live analytics, searchable directories, and printable confirmation cards.

---

## Key Features

- **Executive Dark-Mode Dashboard (`/`)**: Live KPI cards (`Total Registered Students`, `Total Departments`, `Latest Registrations`, and high-contrast `Latest Enrollment` card), interactive Chart.js analytics (`Line`, `Bar`, and `Doughnut` modes), compact `Recent Registrations` feed, `Latest Student Records` table, and `Department Overview` progress bars—computed strictly from `data/students.json`.
- **Validated Student Registration (`/register`)**: 9-field responsive registration form (`Full Name`, `Email`, `Phone`, `USN`, `Department`, `Academic Year`, `Semester`, `Gender`, `City`) with instant client-side feedback, pre-submit confirmation modal, authoritative server-side Flask validation, duplicate Email/USN protection, and input preservation on validation error.
- **Automatic Unique Registration IDs**: Generates sequential IDs (`CC-1001`, `CC-1002`, …) and uses the Post-Redirect-Get (PRG) pattern to redirect to a printable confirmation card.
- **Digital Confirmation Card (`/result/<registration_id>`)**: Displays verified student details with an isolated, ink-friendly white `@media print` card layout.
- **Student Directory with Live Search & Filters (`/students`)**: Search instantly without page reloads across Student Name, Registration ID, Email, and USN; combine with Department and Academic Year filters, Clear Filters, View Profile, Edit, Delete (with confirmation modal), and JSON Export.
- **Student Profile, Edit & Delete (`/student/<id>`, `/edit`, `/delete`)**: Inspect and print individual profiles, update student details with full validation, or delete records cleanly.
- **Departments Overview (`/departments`)**: Visualizes live department-wise headcounts, percentage shares, and largest study-year cohorts.
- **Workspace Settings & JSON Export (`/settings`, `/export/json`)**: Toggle collapsible sidebar preference, inspect live JSON storage status, and download `students.json`.
- **About & Custom 404 Page (`/about`, `404.html`)**: Project documentation and graceful handling for invalid routes or missing student IDs.

---

## Technology Stack

| Layer | Technology | Purpose |
| :--- | :--- | :--- |
| **Backend** | Python 3.10+ & Flask 3.1.3 | Routing (`GET`/`POST`), validation, ID generation, JSON I/O, custom 404 handling |
| **Templating** | Jinja2 3.1.6 | Reusable `base.html` inheritance, dynamic metrics, tables, and safe `| tojson` data injection |
| **Frontend UI** | HTML5, CSS3, Bootstrap 5.3, Bootstrap Icons | Obsidian dark-mode SaaS design, collapsible sidebar, responsive layouts, `@media print` |
| **Client Logic** | Vanilla JavaScript (ES6) | Live directory search/filtering, form validation, modals, counter animations |
| **Data Visualization** | Chart.js 4.4 | Live department-wise (`Line`/`Bar`/`Doughnut`) and academic-year-wise charts |
| **Data Storage** | JSON (`data/students.json`) | Lightweight UTF-8 persistent storage with auto-initialization and safe error recovery |

---

## Project Folder Structure

```text
CampusConnect/
├── app.py                              # Main Flask application & route handlers
├── requirements.txt                    # Exact Python dependencies
├── README.md                           # Project documentation
├── .gitignore                          # GitHub exclusions (venv, cache, secrets)
├── data/
│   └── students.json                   # Persistent JSON student database
├── templates/
│   ├── base.html                       # Common obsidian dark layout & collapsible sidebar
│   ├── index.html                      # Executive dashboard & analytics
│   ├── register.html                   # 9-field student registration form
│   ├── result.html                     # Printable digital confirmation card
│   ├── students.html                   # Searchable & filterable student directory
│   ├── student_details.html            # Printable individual student profile
│   ├── edit_student.html               # Edit student record form
│   ├── departments.html                # Live department overview cards
│   ├── settings.html                   # Workspace settings & storage status
│   ├── about.html                      # Project architecture & overview
│   └── 404.html                        # Custom 404 error page
├── static/
│   ├── css/style.css                   # Obsidian dark theme & print stylesheets
│   ├── js/main.js                      # Live search, validation, Chart.js & UI logic
│   └── images/                         # Static image assets
├── screenshots/                        # Captured screenshots of the running app
│   ├── 01_dashboard.png
│   ├── 02_student_registration.png
│   ├── 03_successful_registration.png
│   ├── 04_student_directory.png
│   ├── 05_search_functionality.png
│   └── 06_department_overview.png
└── documentation/
    ├── CampusConnect_Project_Report.pdf
    └── CampusConnect_Project_Report.html
```

---

## Installation & Setup Instructions

### Prerequisites
- Python **3.10 or higher** installed and added to `PATH`.

### 1. Navigate to the Project Folder
```powershell
cd CampusConnect
```

### 2. Create & Activate a Virtual Environment

**Windows PowerShell:**
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

**macOS / Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies
```powershell
pip install -r requirements.txt
```

### 4. Run the Application
```powershell
python app.py
```

### 5. Open in Browser
Visit the local development server URL:
```text
http://127.0.0.1:5000
```

---

## Application Screenshots

### 1. Executive Dashboard
![CampusConnect Dashboard](screenshots/01_dashboard.png)

### 2. Student Registration Form
![Student Registration Form](screenshots/02_student_registration.png)

### 3. Successful Registration Confirmation Card
![Successful Registration Confirmation Card](screenshots/03_successful_registration.png)

### 4. Student Directory
![Student Directory](screenshots/04_student_directory.png)

### 5. Live Search & Department Filtering
![Search Functionality](screenshots/05_search_functionality.png)

### 6. Department Overview
![Department Overview](screenshots/06_department_overview.png)

---

## Flask Routes Summary

| Method | Route | Description |
| :--- | :--- | :--- |
| `GET` | `/` | Executive Dashboard with live statistics & Chart.js analytics |
| `GET` | `/register` | Display student registration form |
| `POST` | `/register` | Validate, prevent duplicates, assign `CC-XXXX` ID, save & redirect |
| `GET` | `/result/<registration_id>` | Printable digital registration confirmation card |
| `GET` | `/students` | Searchable and filterable student directory |
| `GET` | `/student/<registration_id>` | Individual student profile page |
| `GET / POST` | `/student/<registration_id>/edit` | Edit existing student record |
| `POST` | `/student/<registration_id>/delete` | Delete student record from JSON storage |
| `GET` | `/departments` | Department-wise enrollment summary |
| `GET` | `/settings` | Workspace preferences & storage diagnostics |
| `GET` | `/export/json` | Download `students.json` |
| `GET` | `/about` | Project documentation page |

---

## Current Limitations & Future Enhancements

**Current Limitations:**
- Uses local JSON file storage (`data/students.json`) rather than a multi-user relational database.
- Does not include login authentication or role-based access control.
- Runs on Flask's local development server.

**Future Enhancements:**
- Migrate persistence to **SQLite / MySQL / PostgreSQL** via SQLAlchemy.
- Add **Authentication & Role-Based Access Control (RBAC)** for Admins, Faculty, and Students.
- Deploy to the cloud with HTTPS using **Gunicorn / Waitress**.
- Add CSV/Excel bulk import/export and automated PDF ID card downloads.
