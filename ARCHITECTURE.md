# CampusConnect – System Architecture

**Project Title:** CampusConnect – Smart Student Registration & Campus Directory System  
**Course:** Minor Project 5  
**Name:** NITIN S  
**Batch:** NOVEMBER 2026  

---

## Overall Pipeline Flow

```text
                    [ User / Web Browser ]
                              |
                              v
       [ Presentation Layer: HTML5 / Bootstrap 5 / Dark CSS ]
       (Responsive Sidebar, Forms, Tables, Print Isolation)
                              |
                              v
           [ Client-Side Controller: static/js/main.js ]
         (Live Search, Filters, Form Checks, Chart.js Graphs)
                              |
                              v
                 [ HTTP Request: GET / POST ]
                              |
                              v
            [ Flask Application Server: app.py ]
       (URL Routing, Jinja2 Rendering, Flash Messages, 404)
                              |
                              v
           [ Validation & Business Logic Engine ]
      (9 Required Fields, Email/Phone Regex, Duplicate Check)
                              |
              +---------------+---------------+
              |                               |
              v                               v
   [ Valid & Unique Data ]          [ Invalid / Duplicate ]
              |                               |
              v                               v
  [ Generate ID (CC-XXXX) ]         [ Return HTTP 400 Error ]
    (Auto Sequential ID)          (Show Messages & Keep Inputs)
              |
              v
    [ JSON Storage Layer ]
     (data/students.json)
              |
              v
  [ HTTP 302 PRG Redirect ]
     (/result/CC-XXXX)
              |
              v
[ Printable Confirmation Card & Live Dashboard Update ]
```

---

## Student Directory, Search & CRUD Flow

```text
                 [ GET /students Request ]
                             |
                             v
         [ Load Records from data/students.json ]
            (Safe Auto-Init & Empty Recovery)
                             |
                             v
            [ Render templates/students.html ]
                             |
             +---------------+---------------+
             |               |               |
             v               v               v
   [ Live JS Search ]  [ View Profile ] [ Edit / Delete ]
   (Name, ID, Email,   (/student/<id>)  (/edit & /delete)
    USN, Dept, Year)         |               |
             |               v               v
             v      [ Print Profile ] [ Validate & Save ]
   [ Instant Filtered    (@media print) (data/students.json)
      Table Rows ]
```

---

## Dashboard & Real-Time Analytics Flow

```text
                    [ GET / Request ]
                            |
                            v
           [ load_students() -> data/students.json ]
                            |
                            v
              [ Compute Dynamic Statistics ]
    (Total Students, Active Depts, Recent 5, Dept & Year Shares)
                            |
                            v
       [ Inject Real JSON Payload via Jinja2 | tojson ]
              (<script id="ccDashboardData">)
                            |
                            v
        [ Chart.js Engine in static/js/main.js ]
     (Interactive Line / Bar / Doughnut + White Tooltips)
                            |
                            v
          [ Live Executive Obsidian Dashboard ]
```

---

## Three-Tier Architecture Summary

| Tier | Components | Responsibilities |
| :--- | :--- | :--- |
| **1. Presentation Layer (Client)** | `templates/*.html`, `static/css/style.css`, `static/js/main.js`, Bootstrap 5, Chart.js | Obsidian dark SaaS UI, collapsible sidebar, client-side validation, live search/filtering, Chart.js visualizations, and isolated `@media print` layouts. |
| **2. Application Layer (Backend)** | `app.py` (Python 3.14 + Flask 3.1.3 + Jinja2 3.1.6) | HTTP `GET`/`POST` routing, authoritative 9-field validation, duplicate Email/USN prevention, sequential `CC-XXXX` ID generation, PRG redirects, JSON export, and custom `404` handling. |
| **3. Data Storage Layer (Persistence)** | `data/students.json` | Lightweight UTF-8 JSON array storing all 11 student fields permanently, with automatic initialization (`[]`) and safe error recovery. |
