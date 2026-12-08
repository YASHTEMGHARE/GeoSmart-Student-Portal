import json
import os
import threading
from datetime import datetime, date
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_FILE = BASE_DIR / "users.json"
_LOCK = threading.Lock()


def _empty_store():
    return {"users": [], "attendance": []}


def _read_store():
    DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
    if not DATA_FILE.exists() or DATA_FILE.stat().st_size == 0:
        return _empty_store()
    try:
        with DATA_FILE.open("r", encoding="utf-8") as file:
            data = json.load(file)
    except (json.JSONDecodeError, OSError):
        # Keep a damaged file for recovery rather than silently overwriting it.
        raise RuntimeError(
            f"Cannot read {DATA_FILE}. Check that it contains valid JSON."
        )

    # Accept a simple legacy list of user records, if one exists.
    if isinstance(data, list):
        data = {"users": data, "attendance": []}
    if not isinstance(data, dict):
        raise RuntimeError("users.json must contain a JSON object.")
    data.setdefault("users", [])
    data.setdefault("attendance", [])
    if not isinstance(data["users"], list) or not isinstance(data["attendance"], list):
        raise RuntimeError("users.json has an invalid users/attendance structure.")
    return data


def _write_store(data):
    DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
    temporary = DATA_FILE.with_suffix(".tmp")
    with temporary.open("w", encoding="utf-8") as file:
        json.dump(data, file, indent=2, ensure_ascii=False)
        file.flush()
        os.fsync(file.fileno())
    temporary.replace(DATA_FILE)


def get_user_by_student_id(student_id):
    """Find a user by Student ID (case-insensitive)."""
    with _LOCK:
        data = _read_store()
        return next(
            (user.copy() for user in data["users"]
             if user.get("student_id", "").casefold() == student_id.casefold()),
            None
        )


def get_user_by_student_id_or_email(identifier):
    """Allow login with either the registered Student ID or email address."""
    key = str(identifier).strip().casefold()
    with _LOCK:
        data = _read_store()
        return next(
            (user.copy() for user in data["users"]
             if user.get("student_id", "").casefold() == key
             or user.get("email", "").casefold() == key),
            None
        )


def create_user(user):
    with _LOCK:
        data = _read_store()
        sid = user["student_id"].casefold()
        email = user["email"].casefold()
        if any(u.get("student_id", "").casefold() == sid for u in data["users"]):
            return "student_id"
        if any(u.get("email", "").casefold() == email for u in data["users"]):
            return "email"
        data["users"].append(user)
        _write_store(data)
        return None


def add_attendance(record):
    with _LOCK:
        data = _read_store()
        today = date.today().isoformat()
        already_marked = any(
            row.get("student_id") == record["student_id"]
            and row.get("date") == today
            for row in data["attendance"]
        )
        if already_marked:
            return False
        data["attendance"].append(record)
        _write_store(data)
        return True


def get_attendance_for_student(student_id):
    with _LOCK:
        data = _read_store()
        rows = [
            row.copy() for row in data["attendance"]
            if row.get("student_id") == student_id
        ]
    return sorted(rows, key=lambda row: (row.get("date", ""), row.get("time", "")), reverse=True)
