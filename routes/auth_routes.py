from __future__ import annotations

from flask import Blueprint, jsonify, request

from services import authenticate_admin, session_login, session_logout


auth_bp = Blueprint("auth_bp", __name__)


@auth_bp.post("/api/login")
def login():
    payload = request.get_json(silent=True) or request.form.to_dict()
    username = str(payload.get("username", "")).strip()
    password = str(payload.get("password", "")).strip()

    if not username or not password:
        return jsonify({"success": False, "message": "Username and password are required."}), 400

    result, status_code = authenticate_admin(username, password)
    if result.get("success"):
        session_login(username)
    return jsonify(result), status_code


@auth_bp.post("/api/logout")
def logout():
    session_logout()
    return jsonify({"success": True, "message": "Logged out successfully."}), 200
