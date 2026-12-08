import math
from datetime import datetime
from flask import Blueprint, current_app, jsonify, redirect, render_template, request, session, url_for
from werkzeug.security import generate_password_hash, check_password_hash

from storage import (
    add_attendance, create_user, get_attendance_for_student,
    get_user_by_student_id_or_email
)

routes = Blueprint("routes", __name__)


def login_required():
    return "student_id" in session


def distance_in_metres(lat1, lon1, lat2, lon2):
    earth_radius = 6_371_000
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = math.sin(dlat / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dlon / 2) ** 2
    return earth_radius * 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))


@routes.route("/")
def home():
    return render_template("index.html", logged_in=login_required())


@routes.route("/register")
def register_page():
    if login_required():
        return redirect(url_for("routes.dashboard"))
    return render_template("register.html")


@routes.route("/login")
def login_page():
    if login_required():
        return redirect(url_for("routes.dashboard"))
    return render_template("login.html")


@routes.route("/api/register", methods=["POST"])
def register():
    data = request.get_json(silent=True) or {}
    student_id = str(data.get("student_id", "")).strip()
    name = str(data.get("name", "")).strip()
    email = str(data.get("email", "")).strip().lower()
    password = data.get("password", "")

    if not all([student_id, name, email, password]):
        return jsonify(message="Please fill in all fields."), 400
    if len(student_id) > 40 or len(name) > 100 or len(email) > 150:
        return jsonify(message="One or more fields are too long."), 400
    if "@" not in email or "." not in email.rsplit("@", 1)[-1]:
        return jsonify(message="Enter a valid email address."), 400
    if not isinstance(password, str) or len(password) < 8:
        return jsonify(message="Password must contain at least 8 characters."), 400

    user = {
        "student_id": student_id,
        "name": name,
        "email": email,
        "password_hash": generate_password_hash(password),
        "created_at": datetime.now().isoformat(timespec="seconds")
    }
    try:
        duplicate = create_user(user)
    except Exception:
        current_app.logger.exception("Registration storage error")
        return jsonify(message="Could not save your account. Check users.json permissions and format."), 500

    if duplicate == "student_id":
        return jsonify(message="This Student ID is already registered."), 409
    if duplicate == "email":
        return jsonify(message="This email address is already registered."), 409
    return jsonify(message="Account created successfully. You can now log in.", redirect="/login"), 201


@routes.route("/api/login", methods=["POST"])
def login():
    data = request.get_json(silent=True) or {}
    identifier = str(data.get("student_id", data.get("identifier", ""))).strip()
    password = data.get("password", "")
    if not identifier or not password:
        return jsonify(message="Enter your Student ID or email and password."), 400

    try:
        student = get_user_by_student_id_or_email(identifier)
    except Exception:
        current_app.logger.exception("Login storage error")
        return jsonify(message="Unable to read student data. Check users.json."), 500

    if not student or not student.get("password_hash") or not check_password_hash(student["password_hash"], password):
        return jsonify(message="Invalid Student ID or password."), 401

    session.clear()
    session["student_id"] = student["student_id"]
    session["student_name"] = student["name"]
    return jsonify(message="Login successful.", redirect="/dashboard"), 200


@routes.route("/dashboard")
def dashboard():
    if not login_required():
        return redirect(url_for("routes.login_page"))
    return render_template("dashboard.html", student_name=session.get("student_name", "Student"))


@routes.route("/attendance")
def attendance_page():
    if not login_required():
        return redirect(url_for("routes.login_page"))
    return render_template("attendance.html", student_name=session.get("student_name", "Student"))


@routes.route("/campus-map")
def campus_map_page():
    if not login_required():
        return redirect(url_for("routes.login_page"))
    return render_template(
        "campus_map.html",
        student_name=session.get("student_name", "Student"),
        campus_lat=current_app.config["CAMPUS_LATITUDE"],
        campus_lng=current_app.config["CAMPUS_LONGITUDE"],
        campus_name=current_app.config["CAMPUS_NAME"]
    )


@routes.route("/api/attendance", methods=["POST"])
def mark_attendance():
    if not login_required():
        return jsonify(message="Please log in before marking attendance."), 401

    data = request.get_json(silent=True) or {}
    try:
        latitude = float(data.get("latitude"))
        longitude = float(data.get("longitude"))
        if not math.isfinite(latitude) or not math.isfinite(longitude):
            raise ValueError
        if not (-90 <= latitude <= 90 and -180 <= longitude <= 180):
            raise ValueError
    except (TypeError, ValueError):
        return jsonify(message="Valid GPS coordinates are required."), 400

    campus_lat = current_app.config["CAMPUS_LATITUDE"]
    campus_lng = current_app.config["CAMPUS_LONGITUDE"]
    distance = distance_in_metres(latitude, longitude, campus_lat, campus_lng)
    radius = current_app.config["CAMPUS_RADIUS_METRES"]

    if distance > radius:
        return jsonify(message=f"You are outside the configured campus area ({round(distance)} m away). Attendance was not marked."), 403

    now = datetime.now()
    record = {
        "student_id": session["student_id"],
        "date": now.date().isoformat(),
        "time": now.strftime("%H:%M:%S"),
        "latitude": round(latitude, 7),
        "longitude": round(longitude, 7),
        "distance_from_campus_m": round(distance, 1),
        "status": "Present"
    }
    try:
        saved = add_attendance(record)
    except Exception:
        current_app.logger.exception("Attendance storage error")
        return jsonify(message="Could not save attendance. Check users.json."), 500

    if not saved:
        return jsonify(message="Your attendance has already been marked today."), 409
    return jsonify(message=f"Attendance marked successfully! You are approximately {round(distance)} m from campus."), 201


@routes.route("/api/attendance", methods=["GET"])
def attendance_history():
    if not login_required():
        return jsonify(message="Please log in."), 401
    try:
        records = get_attendance_for_student(session["student_id"])
    except Exception:
        current_app.logger.exception("Attendance history error")
        return jsonify(message="Unable to load attendance history."), 500
    return jsonify(records=records)


@routes.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("routes.home"))
