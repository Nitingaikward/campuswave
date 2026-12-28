"""
CampusConnect - Flask Backend Application
Manages student registrations, validation, and student directory records
stored persistently in data/students.json.
"""

import json
import os
import re
from datetime import datetime
from flask import Flask, Response, abort, flash, redirect, render_template, request, url_for

# Initialize the Flask application
app = Flask(__name__)

# Secret key is used by Flask to securely sign session cookies (for flash messages)
app.secret_key = os.environ.get("SECRET_KEY", "campus-connect-dev-secret-key")

# Build absolute paths relative to this file so data/students.json is always found
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
STUDENTS_FILE = os.path.join(DATA_DIR, "students.json")

# Regular expression pattern for standard email format validation
EMAIL_REGEX = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")

# Dropdown option lists shared with the registration template
DEPARTMENT_OPTIONS = [
    "Computer Science & Engineering",
    "Information Science & Engineering",
    "Artificial Intelligence & Data Science",
    "Electronics & Communication",
    "Electrical & Electronics",
    "Mechanical Engineering",
    "Civil Engineering",
    "Biotechnology",
]

ACADEMIC_YEAR_OPTIONS = [
    "1st Year",
    "2nd Year",
    "3rd Year",
    "4th Year",
]

SEMESTER_OPTIONS = [
    "Semester 1",
    "Semester 2",
    "Semester 3",
    "Semester 4",
    "Semester 5",
    "Semester 6",
    "Semester 7",
    "Semester 8",
]

GENDER_OPTIONS = [
    "Male",
    "Female",
    "Non-Binary",
    "Prefer not to say",
]


# ---------------------------------------------------------------------------
# Helper Functions for JSON File Reading, Writing, and Validation
# ---------------------------------------------------------------------------

def load_students():
    """Read and return the list of student records from data/students.json."""
    os.makedirs(DATA_DIR, exist_ok=True)

    # If the JSON file does not exist yet, create it with an empty list
    if not os.path.exists(STUDENTS_FILE):
        save_students([])
        return []

    try:
        with open(STUDENTS_FILE, "r", encoding="utf-8") as file:
            data = json.load(file)
            # Ensure the loaded JSON root is a list of student dictionaries
            if isinstance(data, list):
                return [item for item in data if isinstance(item, dict)]
            return []
    except (json.JSONDecodeError, OSError):
        # Return an empty list if the file is empty or unreadable
        return []


def save_students(students):
    """Write the full list of student records to data/students.json."""
    os.makedirs(DATA_DIR, exist_ok=True)
    with open(STUDENTS_FILE, "w", encoding="utf-8") as file:
        json.dump(students, file, indent=4, ensure_ascii=False)


def generate_registration_id(students):
    """
    Generate a unique registration ID (e.g., CC-1001, CC-1002).
    Checks all existing records to guarantee there are never collisions.
    """
    existing_ids = {
        str(student.get("registration_id", "")).upper()
        for student in students
    }

    # Find the highest numeric suffix used so far, starting from 1000
    highest_number = 1000
    for reg_id in existing_ids:
        if reg_id.startswith("CC-"):
            number_part = reg_id[3:]
            if number_part.isdigit():
                highest_number = max(highest_number, int(number_part))

    next_number = highest_number + 1
    candidate_id = f"CC-{next_number}"

    # Safety loop in case an ID already exists
    while candidate_id in existing_ids:
        next_number += 1
        candidate_id = f"CC-{next_number}"

    return candidate_id


def is_valid_email(email):
    """Return True if the email matches a standard email format."""
    return bool(EMAIL_REGEX.fullmatch(email))


def clean_and_validate_phone(phone):
    """
    Remove spaces and hyphens from a phone string and verify it is 10 digits.
    Returns (is_valid, cleaned_phone).
    """
    cleaned = phone.replace(" ", "").replace("-", "")
    if cleaned.isdigit() and len(cleaned) == 10:
        return True, cleaned
    return False, phone


def get_register_options():
    """Return dropdown choice lists for rendering templates/register.html."""
    return {
        "departments": DEPARTMENT_OPTIONS,
        "academic_years": ACADEMIC_YEAR_OPTIONS,
        "semesters": SEMESTER_OPTIONS,
        "genders": GENDER_OPTIONS,
    }


def find_student_by_id(students, registration_id):
    """Find a student dictionary by registration_id (case-insensitive)."""
    target_id = str(registration_id or "").strip().upper()
    return next(
        (
            s for s in students
            if str(s.get("registration_id", "")).strip().upper() == target_id
        ),
        None,
    )


def validate_registration_form(form_data, existing_students, exclude_registration_id=None):
    """
    Validate all 9 student registration fields.
    When exclude_registration_id is provided (for Edit), duplicate checks ignore that student.
    Returns (errors_list, field_errors_dict, cleaned_data_dict).
    """
    errors = []
    field_errors = {}
    excluded_id = str(exclude_registration_id).strip().upper() if exclude_registration_id else None

    def add_error(field_name, message):
        errors.append(message)
        if field_name not in field_errors:
            field_errors[field_name] = message

    # Extract and trim user inputs across all 9 required fields
    full_name = form_data.get("full_name", "").strip()
    email = form_data.get("email", "").strip()
    phone = form_data.get("phone", "").strip()
    usn = form_data.get("usn", "").strip().upper()
    department = form_data.get("department", "").strip()
    academic_year = form_data.get("academic_year", "").strip()
    semester = form_data.get("semester", "").strip()
    gender = form_data.get("gender", "").strip()
    city = form_data.get("city", "").strip()

    # 1. Full Name validation
    if not full_name:
        add_error("full_name", "Full Name is required.")
    elif len(full_name) < 2:
        add_error("full_name", "Full Name must be at least 2 characters long.")

    # 2. Email validation (required + format + duplicate check)
    if not email:
        add_error("email", "Email address is required.")
    elif not is_valid_email(email):
        add_error("email", "Please enter a valid email address (e.g., student@campus.edu).")
    else:
        duplicate_email = any(
            str(student.get("email", "")).strip().lower() == email.lower()
            and str(student.get("registration_id", "")).strip().upper() != excluded_id
            for student in existing_students
        )
        if duplicate_email:
            add_error(
                "email",
                f"The email '{email}' is already registered. Please use a different email address.",
            )

    # 3. Phone validation (required + 10 digits)
    cleaned_phone = phone
    if not phone:
        add_error("phone", "Phone number is required.")
    else:
        phone_valid, candidate_phone = clean_and_validate_phone(phone)
        if not phone_valid:
            add_error("phone", "Please enter a valid 10-digit phone number (digits only).")
        else:
            cleaned_phone = candidate_phone

    # 4. USN validation (required + alphanumeric format + duplicate check)
    if not usn:
        add_error("usn", "USN (University Seat Number) is required.")
    elif not usn.isalnum() or len(usn) < 4:
        add_error("usn", "USN must contain at least 4 letters/numbers without spaces (e.g., 1RV23CS001).")
    else:
        duplicate_usn = any(
            str(student.get("usn", "")).strip().upper() == usn
            and str(student.get("registration_id", "")).strip().upper() != excluded_id
            for student in existing_students
        )
        if duplicate_usn:
            add_error(
                "usn",
                f"A student with USN '{usn}' is already registered. Duplicate USNs are not allowed.",
            )

    # 5. Department validation
    if not department:
        add_error("department", "Please select a Department.")

    # 6. Academic Year validation
    if not academic_year:
        add_error("academic_year", "Please select an Academic Year.")

    # 7. Semester validation
    if not semester:
        add_error("semester", "Please select a Semester.")

    # 8. Gender validation
    if not gender:
        add_error("gender", "Please select a Gender option.")

    # 9. City validation
    if not city:
        add_error("city", "City is required.")
    elif len(city) < 2:
        add_error("city", "Please enter a valid city name (at least 2 characters).")

    cleaned_data = {
        "full_name": full_name,
        "email": email,
        "phone": cleaned_phone,
        "usn": usn,
        "department": department,
        "academic_year": academic_year,
        "semester": semester,
        "gender": gender,
        "city": city,
    }

    return errors, field_errors, cleaned_data


# ---------------------------------------------------------------------------
# Application Routes
# ---------------------------------------------------------------------------

@app.route("/", methods=["GET"])
def index():
    """1. GET / - Render the CampusConnect home page with dynamic JSON stats."""
    students = load_students()
    total_students = len(students)
    recent_students = list(reversed(students[-5:]))

    # Count students per department dynamically from JSON records
    dept_tally = {}
    for student in students:
        dept_name = str(student.get("department", "")).strip()
        if dept_name:
            dept_tally[dept_name] = dept_tally.get(dept_name, 0) + 1

    # Build sorted department overview list with counts and percentages
    department_overview = [
        {
            "name": name,
            "count": count,
            "percentage": round((count / total_students) * 100, 1) if total_students > 0 else 0,
        }
        for name, count in sorted(dept_tally.items(), key=lambda item: (-item[1], item[0]))
    ]

    # Count students per academic year dynamically from JSON records
    year_tally = {}
    for student in students:
        year_name = str(student.get("academic_year", student.get("year", ""))).strip()
        if year_name:
            year_tally[year_name] = year_tally.get(year_name, 0) + 1

    # Order standard academic years first (1st..4th Year), then any extra values alphabetically
    ordered_year_names = [yr for yr in ACADEMIC_YEAR_OPTIONS if yr in year_tally]
    ordered_year_names.extend(
        sorted(yr for yr in year_tally if yr not in ACADEMIC_YEAR_OPTIONS)
    )
    year_overview = [
        {
            "name": yr,
            "count": year_tally[yr],
            "percentage": round((year_tally[yr] / total_students) * 100, 1) if total_students > 0 else 0,
        }
        for yr in ordered_year_names
    ]

    return render_template(
        "index.html",
        total_students=total_students,
        department_count=len(dept_tally),
        department_overview=department_overview,
        year_overview=year_overview,
        recent_students=recent_students,
    )


@app.route("/register", methods=["GET"])
def register():
    """2. GET /register - Display the student registration form."""
    students = load_students()
    return render_template(
        "register.html",
        errors=[],
        field_errors={},
        form_data={},
        total_students=len(students),
        **get_register_options(),
    )


@app.route("/register", methods=["POST"])
def register_post():
    """3. POST /register - Validate form input and save a new student record."""
    students = load_students()
    errors, field_errors, cleaned_data = validate_registration_form(request.form, students)

    # If validation fails, preserve submitted values and display friendly errors
    if errors:
        flash("Please review the highlighted fields below and correct any errors.", "error")
        return (
            render_template(
                "register.html",
                errors=errors,
                field_errors=field_errors,
                form_data=cleaned_data,
                total_students=len(students),
                **get_register_options(),
            ),
            400,
        )

    # Build the new student dictionary with a unique registration ID
    new_student = {
        "registration_id": generate_registration_id(students),
        "full_name": cleaned_data["full_name"],
        "email": cleaned_data["email"],
        "phone": cleaned_data["phone"],
        "usn": cleaned_data["usn"],
        "department": cleaned_data["department"],
        "academic_year": cleaned_data["academic_year"],
        "semester": cleaned_data["semester"],
        "gender": cleaned_data["gender"],
        "city": cleaned_data["city"],
        "registered_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "status": "Confirmed",
    }

    # Save persistently to data/students.json
    students.append(new_student)
    save_students(students)

    flash("Student registration completed successfully!", "success")
    return redirect(url_for("registration_result", registration_id=new_student["registration_id"]))


@app.route("/result/<registration_id>", methods=["GET"])
def registration_result(registration_id):
    """Display the digital confirmation card after a successful registration."""
    all_students = load_students()
    target_id = registration_id.strip().upper()
    matched_student = next(
        (
            s for s in all_students
            if str(s.get("registration_id", "")).strip().upper() == target_id
        ),
        None,
    )
    if matched_student is None:
        abort(404, description=f"No registration confirmation found for ID '{registration_id}'.")

    return render_template("result.html", student=matched_student)


@app.route("/students", methods=["GET"])
def students():
    """4. GET /students - Display the student directory with search and filters."""
    all_students = load_students()

    # Extract query parameters for search, department filter, and academic year filter
    search_query = request.args.get("q", "").strip()
    department_filter = request.args.get("department", "").strip()
    academic_year_filter = request.args.get("academic_year", "").strip()

    filtered_students = all_students

    # Search by student name, registration ID, or email (plus USN for convenience)
    if search_query:
        query_lower = search_query.lower()
        filtered_students = [
            s for s in filtered_students
            if query_lower in str(s.get("full_name", "")).lower()
            or query_lower in str(s.get("registration_id", "")).lower()
            or query_lower in str(s.get("email", "")).lower()
            or query_lower in str(s.get("usn", "")).lower()
        ]

    # Filter by exact department match (case-insensitive)
    if department_filter:
        filtered_students = [
            s for s in filtered_students
            if str(s.get("department", "")).strip().lower() == department_filter.lower()
        ]

    # Filter by exact academic year match (case-insensitive)
    if academic_year_filter:
        filtered_students = [
            s for s in filtered_students
            if str(s.get("academic_year", s.get("year", ""))).strip().lower()
            == academic_year_filter.lower()
        ]

    # Build filter dropdown lists combining standard options and any custom values in JSON
    departments = list(DEPARTMENT_OPTIONS)
    for s in all_students:
        dept = str(s.get("department", "")).strip()
        if dept and dept not in departments:
            departments.append(dept)

    academic_years = list(ACADEMIC_YEAR_OPTIONS)
    for s in all_students:
        yr = str(s.get("academic_year", s.get("year", ""))).strip()
        if yr and yr not in academic_years:
            academic_years.append(yr)

    has_active_filters = bool(search_query or department_filter or academic_year_filter)

    return render_template(
        "students.html",
        students=filtered_students,
        total_students=len(all_students),
        search_query=search_query,
        department_filter=department_filter,
        academic_year_filter=academic_year_filter,
        departments=departments,
        academic_years=academic_years,
        has_active_filters=has_active_filters,
    )


@app.route("/student/<registration_id>", methods=["GET"])
def student_details(registration_id):
    """5. GET /student/<registration_id> - Retrieve details for a single student."""
    all_students = load_students()
    target_id = registration_id.strip().upper()

    # Search for a matching student by registration_id
    matched_student = next(
        (
            s for s in all_students
            if str(s.get("registration_id", "")).strip().upper() == target_id
        ),
        None,
    )

    # Trigger custom 404 page if no matching student record exists
    if matched_student is None:
        abort(404, description=f"No student found with Registration ID '{registration_id}'.")

    return render_template("student_details.html", student=matched_student)


@app.route("/student/<registration_id>/edit", methods=["GET"])
def edit_student(registration_id):
    """Display the edit form for an existing student record."""
    all_students = load_students()
    matched_student = find_student_by_id(all_students, registration_id)
    if matched_student is None:
        abort(404, description=f"No student found with Registration ID '{registration_id}'.")

    return render_template(
        "edit_student.html",
        student=matched_student,
        form_data=matched_student,
        errors=[],
        field_errors={},
        **get_register_options(),
    )


@app.route("/student/<registration_id>/edit", methods=["POST"])
def edit_student_post(registration_id):
    """Validate and persist updates to an existing student record."""
    all_students = load_students()
    matched_student = find_student_by_id(all_students, registration_id)
    if matched_student is None:
        abort(404, description=f"No student found with Registration ID '{registration_id}'.")

    errors, field_errors, cleaned_data = validate_registration_form(
        request.form,
        all_students,
        exclude_registration_id=matched_student["registration_id"],
    )

    if errors:
        flash("Please review the highlighted fields before saving changes.", "error")
        return (
            render_template(
                "edit_student.html",
                student=matched_student,
                form_data=cleaned_data,
                errors=errors,
                field_errors=field_errors,
                **get_register_options(),
            ),
            400,
        )

    matched_student.update(cleaned_data)
    save_students(all_students)

    flash(f"Student profile '{matched_student['registration_id']}' updated successfully.", "success")
    return redirect(url_for("student_details", registration_id=matched_student["registration_id"]))


@app.route("/student/<registration_id>/delete", methods=["POST"])
def delete_student(registration_id):
    """Remove an existing student record from data/students.json."""
    all_students = load_students()
    matched_student = find_student_by_id(all_students, registration_id)
    if matched_student is None:
        abort(404, description=f"No student found with Registration ID '{registration_id}'.")

    target_id = matched_student["registration_id"]
    remaining = [
        s for s in all_students
        if str(s.get("registration_id", "")).strip().upper() != target_id.upper()
    ]
    save_students(remaining)

    flash(f"Student '{matched_student.get('full_name', target_id)}' ({target_id}) was removed from the directory.", "success")
    return redirect(url_for("students"))


@app.route("/departments", methods=["GET"])
def departments_page():
    """Display dynamic department overview cards computed from data/students.json."""
    all_students = load_students()
    total_students = len(all_students)

    dept_map = {}
    for s in all_students:
        dept = str(s.get("department", "")).strip()
        if not dept:
            continue
        if dept not in dept_map:
            dept_map[dept] = {"name": dept, "count": 0, "years": {}}
        dept_map[dept]["count"] += 1
        yr = str(s.get("academic_year", s.get("year", ""))).strip()
        if yr:
            dept_map[dept]["years"][yr] = dept_map[dept]["years"].get(yr, 0) + 1

    department_cards = []
    for name, info in sorted(dept_map.items(), key=lambda item: (-item[1]["count"], item[0])):
        top_year = (
            max(info["years"].items(), key=lambda x: x[1])[0]
            if info["years"]
            else "—"
        )
        department_cards.append(
            {
                "name": name,
                "count": info["count"],
                "percentage": round((info["count"] / total_students) * 100, 1) if total_students > 0 else 0,
                "top_year": top_year,
            }
        )

    return render_template(
        "departments.html",
        department_cards=department_cards,
        total_students=total_students,
        total_departments=len(department_cards),
        available_departments=DEPARTMENT_OPTIONS,
    )


@app.route("/settings", methods=["GET"])
def settings_page():
    """Display live CampusConnect system status, UI preferences, and JSON export."""
    all_students = load_students()
    dept_count = len({str(s.get("department", "")).strip() for s in all_students if str(s.get("department", "")).strip()})
    file_size = os.path.getsize(STUDENTS_FILE) if os.path.exists(STUDENTS_FILE) else 0

    return render_template(
        "settings.html",
        total_students=len(all_students),
        department_count=dept_count,
        storage_file="data/students.json",
        storage_size_bytes=file_size,
    )


@app.route("/export/json", methods=["GET"])
def export_students_json():
    """Download the live data/students.json records as a JSON attachment."""
    all_students = load_students()
    payload = json.dumps(all_students, indent=4, ensure_ascii=False)
    return Response(
        payload,
        mimetype="application/json",
        headers={"Content-Disposition": "attachment; filename=campusconnect_students.json"},
    )


@app.route("/about", methods=["GET"])
def about():
    """6. GET /about - Render the About CampusConnect page."""
    students_count = len(load_students())
    return render_template("about.html", total_students=students_count)


# ---------------------------------------------------------------------------
# Custom Error Handlers
# ---------------------------------------------------------------------------

@app.errorhandler(404)
def page_not_found(error):
    """Render custom 404 template when a route or student ID is not found."""
    error_message = getattr(
        error,
        "description",
        "The page you are looking for could not be found.",
    )
    return render_template("404.html", error_message=error_message), 404


# ---------------------------------------------------------------------------
# Entry Point
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    app.run(debug=True)
