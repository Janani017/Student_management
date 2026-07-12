from __future__ import annotations

import math
import re
from functools import wraps
from typing import Any

from flask import has_request_context, session
from sqlalchemy import asc, desc, or_ as sql_or
from werkzeug.security import check_password_hash

from config import Config
from database import db
import database
from models import Student


EMAIL_PATTERN = re.compile(r"^[^\s@]+@[^\s@]+\.[^\s@]+$")
PHONE_PATTERN = re.compile(r"^\d{10}$")


def normalize_text(value: Any) -> str:
    return str(value).strip() if value is not None else ""


def parse_student_payload(payload: dict[str, Any]) -> dict[str, Any]:
    return {
        "student_id": normalize_text(payload.get("student_id")),
        "name": normalize_text(payload.get("name")),
        "gender": normalize_text(payload.get("gender")),
        "age": normalize_text(payload.get("age")),
        "department": normalize_text(payload.get("department")),
        "year": normalize_text(payload.get("year")),
        "section": normalize_text(payload.get("section")),
        "email": normalize_text(payload.get("email")),
        "phone": normalize_text(payload.get("phone")),
        "address": normalize_text(payload.get("address")),
    }


def validate_student_data(data: dict[str, Any], student_pk: int | None = None) -> dict[str, str]:
    errors: dict[str, str] = {}

    if not data["student_id"]:
        errors["student_id"] = "Student ID is required."
    elif len(data["student_id"]) > 50:
        errors["student_id"] = "Student ID must be 50 characters or fewer."
    else:
        query = Student.query.filter_by(student_id=data["student_id"])
        if student_pk is not None:
            query = query.filter(Student.id != student_pk)
        if query.first() is not None:
            errors["student_id"] = "Student ID must be unique."

    for field in ("name", "department", "year"):
        if not data[field]:
            errors[field] = f"{field.replace('_', ' ').title()} is required."

    if not data["gender"]:
        errors["gender"] = "Gender is required."

    if not data["section"]:
        errors["section"] = "Section is required."

    if not data["address"]:
        errors["address"] = "Address is required."

    if not data["email"]:
        errors["email"] = "Email is required."
    elif not EMAIL_PATTERN.match(data["email"]):
        errors["email"] = "Email format is invalid."

    if not data["phone"]:
        errors["phone"] = "Phone number is required."
    elif not PHONE_PATTERN.match(data["phone"]):
        errors["phone"] = "Phone number must contain exactly 10 digits."

    if not data["age"]:
        errors["age"] = "Age is required."
    else:
        try:
            age = int(data["age"])
            if age < 16 or age > 40:
                errors["age"] = "Age must be between 16 and 40."
        except ValueError:
            errors["age"] = "Age must be a valid number."

    return errors


def student_query(sort_by: str = "id", sort_order: str = "desc"):
    sort_map = {
        "id": Student.id,
        "student_id": Student.student_id,
        "name": Student.name,
        "department": Student.department,
        "year": Student.year,
        "email": Student.email,
        "phone": Student.phone,
    }
    column = sort_map.get(sort_by, Student.id)
    return Student.query.order_by(desc(column) if sort_order.lower() == "desc" else asc(column))


def list_students(
    search: str = "",
    page: int = 1,
    per_page: int = 10,
    sort_by: str = "id",
    sort_order: str = "desc",
) -> dict[str, Any]:
    with database.flask_app.app_context():
        query = student_query(sort_by=sort_by, sort_order=sort_order)
        search_term = normalize_text(search)

        if search_term:
            like_value = f"%{search_term}%"
            query = query.filter(
                sql_or(
                    Student.student_id.ilike(like_value),
                    Student.name.ilike(like_value),
                    Student.department.ilike(like_value),
                    Student.year.ilike(like_value),
                )
            )

        total = query.count()
        total_pages = max(1, math.ceil(total / per_page)) if total else 1
        page = max(1, min(page, total_pages))
        items = query.offset((page - 1) * per_page).limit(per_page).all()

        return {
            "items": [item.to_dict() for item in items],
            "page": page,
            "per_page": per_page,
            "total": total,
            "total_pages": total_pages,
        }


def get_student_by_pk(student_pk: int) -> Student | None:
    with database.flask_app.app_context():
        return Student.query.get(student_pk)


def get_student_by_student_id(student_id: str) -> Student | None:
    with database.flask_app.app_context():
        return Student.query.filter_by(student_id=student_id).first()


def create_student(payload: dict[str, Any]) -> tuple[dict[str, Any], int]:
    with database.flask_app.app_context():
        data = parse_student_payload(payload)
        errors = validate_student_data(data)
        if errors:
            return {"success": False, "message": "Please correct the highlighted errors.", "errors": errors}, 400

        student = Student(
            student_id=data["student_id"],
            name=data["name"],
            gender=data["gender"],
            age=int(data["age"]),
            department=data["department"],
            year=data["year"],
            section=data["section"],
            email=data["email"],
            phone=data["phone"],
            address=data["address"],
        )
        db.session.add(student)
        db.session.commit()
        return {
            "success": True,
            "message": "Student added successfully.",
            "student": student.to_dict(),
        }, 201


def update_student(student_pk: int, payload: dict[str, Any]) -> tuple[dict[str, Any], int]:
    with database.flask_app.app_context():
        student = Student.query.get(student_pk)
        if student is None:
            return {"success": False, "message": "Student record not found."}, 404

        data = parse_student_payload(payload)
        errors = validate_student_data(data, student_pk=student_pk)
        if errors:
            return {"success": False, "message": "Please correct the highlighted errors.", "errors": errors}, 400

        student.student_id = data["student_id"]
        student.name = data["name"]
        student.gender = data["gender"]
        student.age = int(data["age"])
        student.department = data["department"]
        student.year = data["year"]
        student.section = data["section"]
        student.email = data["email"]
        student.phone = data["phone"]
        student.address = data["address"]
        db.session.commit()

        return {
            "success": True,
            "message": "Student updated successfully.",
            "student": student.to_dict(),
        }, 200


def delete_student(student_pk: int) -> tuple[dict[str, Any], int]:
    with database.flask_app.app_context():
        student = Student.query.get(student_pk)
        if student is None:
            return {"success": False, "message": "Student record not found."}, 404

        db.session.delete(student)
        db.session.commit()
        return {"success": True, "message": "Student deleted successfully."}, 200


def dashboard_stats() -> dict[str, Any]:
    with database.flask_app.app_context():
        return {
            "total_students": Student.query.count(),
            "departments": db.session.query(Student.department).distinct().count(),
        }


def authenticate_admin(username: str, password: str) -> tuple[dict[str, Any], int]:
    if username != Config.ADMIN_USERNAME:
        return {"success": False, "message": "Invalid username or password."}, 401

    if not check_password_hash(Config.ADMIN_PASSWORD_HASH, password):
        return {"success": False, "message": "Invalid username or password."}, 401

    return {"success": True, "message": "Login successful."}, 200


def session_login(username: str) -> None:
    if has_request_context():
        session["admin_logged_in"] = True
        session["admin_username"] = username
        session.permanent = True


def session_logout() -> None:
    if has_request_context():
        session.pop("admin_logged_in", None)
        session.pop("admin_username", None)


def session_is_authenticated() -> bool:
    if not has_request_context():
        return False
    return bool(session.get("admin_logged_in"))


def session_username() -> str:
    if not has_request_context():
        return Config.ADMIN_USERNAME
    return str(session.get("admin_username") or Config.ADMIN_USERNAME)


def require_admin_session(view_function):
    @wraps(view_function)
    def wrapped(*args, **kwargs):
        if not session_is_authenticated():
            return {"success": False, "message": "Authentication required."}, 401
        return view_function(*args, **kwargs)

    return wrapped
