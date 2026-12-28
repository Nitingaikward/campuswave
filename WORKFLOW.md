# CampusConnect – System & Application Workflow

**Project Title:** CampusConnect – Smart Student Registration & Campus Directory System  
**Course:** Minor Project 5  
**Name:** NITIN S  
**Batch:** NOVEMBER 2026  

---

## 1. High-Level System Architecture Flow

CampusConnect uses a three-tier web architecture (**Browser UI → Python Flask Backend → JSON File Storage**) where every metric, table, and chart is generated dynamically from live records in `data/students.json`.

```mermaid
flowchart LR
    U["User / Browser UI<br/>(HTML5, Bootstrap 5, JS, Chart.js)"] -->|HTTP GET / POST| F["Flask Backend<br/>(app.py)"]
    F -->|Read / Write UTF-8 JSON| D["Persistent Storage<br/>(data/students.json)"]
    D -->|Student Records List| F
    F -->|Rendered Jinja2 HTML / 302 Redirect| U
```

---

## 2. Student Registration Workflow (`GET /register` → `POST /register`)

This is the primary data-entry pipeline of CampusConnect, protected by **dual-layer validation** (client-side JavaScript + authoritative server-side Python) and the **Post-Redirect-Get (PRG)** pattern.

```mermaid
flowchart TD
    A["1. User opens GET /register"] --> B["2. Fills 9 Required Fields<br/>(Name, Email, Phone, USN, Dept, Year, Sem, Gender, City)"]
    B --> C["3. Client-Side JS Validation<br/>(static/js/main.js)"]
    C -->|Invalid| B
    C -->|Valid| D["4. Pre-Submit Confirmation Modal"]
    D -->|Confirm| E["5. HTTP POST /register<br/>(app.py)"]
    E --> F{"6. Server Validation &<br/>Unique Email / USN?"}
    F -->|No| G["Return HTTP 400<br/>Show Friendly Errors & Preserve Form Inputs"]
    G --> B
    F -->|Yes| H["7. Generate Unique Sequential ID<br/>(CC-1001, CC-1002, ...)"]
    H --> I["8. Append Record with Timestamp &<br/>Save to data/students.json"]
    I --> J["9. HTTP 302 Redirect (PRG)<br/>→ /result/CC-XXXX"]
    J --> K["10. Display Printable Digital<br/>Registration Confirmation Card"]
```

### Step-by-Step Breakdown
1. **Form Rendering (`GET /register`):** Flask loads `templates/register.html` with configured dropdown lists (Departments, Academic Years, Semesters, Gender) and the current enrolled count.
2. **Client-Side Checks (`static/js/main.js`):** As the user types or submits, JavaScript auto-uppercases the USN, checks email format, verifies a 10-digit phone number, and opens a confirmation modal summarizing all 9 values before posting.
3. **Server-Side Validation (`app.py`):** `validate_student_form()` validates every required field, normalizes phone digits, checks email regex, and scans `data/students.json` to block duplicate Emails (case-insensitive) and duplicate USNs.
4. **Error Preservation:** If any check fails, Flask returns HTTP `400` and re-renders `register.html` with clear error messages while preserving all values the user already typed.
5. **ID Generation & Persistence:** `generate_registration_id()` computes the next sequential ID (`CC-1001`, `CC-1002`, …), stamps `registered_at` (`YYYY-MM-DD HH:MM:SS`), and writes the updated array to `data/students.json`.
6. **PRG Redirect (`302` → `/result/<registration_id>`):** Redirecting after `POST` prevents accidental duplicate registrations if the user refreshes the confirmation page.

---

## 3. Executive Dashboard & Live Analytics Workflow (`GET /`)

1. User visits `http://127.0.0.1:5000/`.
2. `app.py` calls `load_students()` to read all records from `data/students.json`.
3. Backend computes live statistics with **zero hardcoded numbers**:
   - `total_students` — total enrolled records
   - `department_count` — number of active departments represented
   - `recent_students` — latest 5 registrations (newest first)
   - `department_overview` — count & percentage share per department
   - `year_overview` — count & percentage share per academic year
4. Jinja2 renders `templates/index.html` and injects the real summary payload via `<script id="ccDashboardData" type="application/json">{{ ... | tojson }}</script>`.
5. `static/js/main.js` parses `#ccDashboardData`, animates KPI counters, and renders interactive **Chart.js** graphs (**Line**, **Bar**, and **Doughnut** views) with click-to-filter navigation into `/students`.

---

## 4. Student Directory, Live Search & CRUD Workflow

```mermaid
flowchart LR
    DIR["GET /students<br/>(All JSON Records)"] --> SEARCH["Live JS Search & Filters<br/>(Name, ID, Email, USN, Dept, Year)"]
    SEARCH --> VIEW["View Profile<br/>GET /student/CC-XXXX"]
    SEARCH --> EDIT["Edit Record<br/>GET/POST /student/CC-XXXX/edit"]
    SEARCH --> DEL["Modal Delete<br/>POST /student/CC-XXXX/delete"]
    DIR --> EXP["Export Data<br/>GET /export/json"]
```

- **Live Filtering (No Reload):** Typing in the search box or choosing a Department / Academic Year filter immediately filters visible table rows via `matchesDirectoryFilters()` in `static/js/main.js`. Clicking **Clear Filters** resets all criteria instantly.
- **Individual Student Profile (`GET /student/<registration_id>`):** Fetches the matching record dynamically and renders `templates/student_details.html` with an isolated `@media print` profile layout.
- **Edit Student (`GET / POST /student/<registration_id>/edit`):** Pre-fills existing details, runs full server-side validation (excluding the student's own ID from duplicate checks), updates `data/students.json`, and redirects back with a confirmation flash message.
- **Delete Student (`POST /student/<registration_id>/delete`):** Triggered only after confirming in the Bootstrap delete modal; removes the matching record from `data/students.json` and refreshes the directory.
- **Departments & Settings (`GET /departments`, `GET /settings`, `GET /export/json`):** Provides live department cards, collapsible sidebar preference persistence (`localStorage`), storage diagnostics, and one-click JSON download.

---

## 5. Error Handling & Data Safety Workflow

- **Missing or Corrupted JSON File:** `ensure_data_file()` and `load_students()` automatically initialize `data/students.json` with `[]` if missing and safely fall back to an empty list if unreadable, preventing server crashes.
- **Invalid Routes or Non-Existent IDs:** Any unknown URL or invalid `registration_id` (e.g., `/student/CC-9999`) triggers `@app.errorhandler(404)` and renders the custom branded `templates/404.html` page with HTTP status `404`.

---

## 6. Quick Viva Reference Table

| Feature | Route | HTTP Method | Key File(s) |
| :--- | :--- | :--- | :--- |
| Executive Dashboard & Charts | `/` | `GET` | `app.py`, `templates/index.html`, `static/js/main.js` |
| Registration Form | `/register` | `GET` | `app.py`, `templates/register.html` |
| Submit & Validate Registration | `/register` | `POST` | `app.py`, `data/students.json` |
| Printable Confirmation Card | `/result/<id>` | `GET` | `app.py`, `templates/result.html`, `static/css/style.css` |
| Directory, Search & Filters | `/students` | `GET` | `app.py`, `templates/students.html`, `static/js/main.js` |
| Student Profile & Print | `/student/<id>` | `GET` | `app.py`, `templates/student_details.html` |
| Edit Student | `/student/<id>/edit` | `GET`, `POST` | `app.py`, `templates/edit_student.html` |
| Delete Student | `/student/<id>/delete` | `POST` | `app.py`, `templates/students.html` |
| Department Overview | `/departments` | `GET` | `app.py`, `templates/departments.html` |
| Settings & JSON Export | `/settings`, `/export/json` | `GET` | `app.py`, `templates/settings.html` |
| About & Custom 404 | `/about`, any invalid URL | `GET` | `app.py`, `templates/about.html`, `templates/404.html` |
