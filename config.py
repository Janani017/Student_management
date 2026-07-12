from __future__ import annotations

from datetime import timedelta
import os

from werkzeug.security import generate_password_hash


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "student-record-management-secret-key")
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "DATABASE_URL", "sqlite:///student_records.db"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    ADMIN_USERNAME = os.environ.get("ADMIN_USERNAME", "admin")
    ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD", "admin123")
    ADMIN_PASSWORD_HASH = generate_password_hash(ADMIN_PASSWORD)
    PERMANENT_SESSION_LIFETIME = timedelta(hours=8)
