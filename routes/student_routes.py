from __future__ import annotations

from flask import Blueprint, jsonify, request

from services import (
    create_student,
    dashboard_stats,
    delete_student,
    get_student_by_pk,
    get_student_by_student_id,
    list_students,
    require_admin_session,
    update_student,
)


student_bp = Blueprint("student_bp", __name__)


@student_bp.get("/api/students")
@require_admin_session
def api_students():
    page = int(request.args.get("page", 1))
    per_page = int(request.args.get("per_page", 10))
    search = request.args.get("search", "")
    sort_by = request.args.get("sort_by", "id")
    sort_order = request.args.get("sort_order", "desc")
    return jsonify(list_students(search=search, page=page, per_page=per_page, sort_by=sort_by, sort_order=sort_order))


@student_bp.get("/api/student/<int:student_pk>")
@require_admin_session
def api_student_detail_by_pk(student_pk: int):
    student = get_student_by_pk(student_pk)
    if student is None:
        return jsonify({"success": False, "message": "Student record not found."}), 404
    return jsonify({"success": True, "student": student.to_dict()}), 200


@student_bp.get("/api/student/")
@require_admin_session
def api_student_detail_by_query():
    student_pk = request.args.get("id")
    student_id = request.args.get("student_id")

    student = None
    if student_pk:
        student = get_student_by_pk(int(student_pk))
    elif student_id:
        student = get_student_by_student_id(student_id)

    if student is None:
        return jsonify({"success": False, "message": "Student record not found."}), 404

    return jsonify({"success": True, "student": student.to_dict()}), 200


@student_bp.post("/api/student")
@require_admin_session
def api_create_student():
    payload = request.get_json(silent=True) or request.form.to_dict()
    result, status_code = create_student(payload)
    return jsonify(result), status_code


@student_bp.put("/api/student/<int:student_pk>")
@require_admin_session
def api_update_student_by_pk(student_pk: int):
    payload = request.get_json(silent=True) or request.form.to_dict()
    result, status_code = update_student(student_pk, payload)
    return jsonify(result), status_code


@student_bp.put("/api/student/")
@require_admin_session
def api_update_student_by_query():
    payload = request.get_json(silent=True) or request.form.to_dict()
    student_pk = payload.get("id") or request.args.get("id")
    if not student_pk:
        return jsonify({"success": False, "message": "Student ID is required."}), 400
    result, status_code = update_student(int(student_pk), payload)
    return jsonify(result), status_code


@student_bp.delete("/api/student/<int:student_pk>")
@require_admin_session
def api_delete_student_by_pk(student_pk: int):
    result, status_code = delete_student(student_pk)
    return jsonify(result), status_code


@student_bp.delete("/api/student/")
@require_admin_session
def api_delete_student_by_query():
    student_pk = request.args.get("id")
    if not student_pk:
        return jsonify({"success": False, "message": "Student ID is required."}), 400
    result, status_code = delete_student(int(student_pk))
    return jsonify(result), status_code


@student_bp.get("/api/dashboard/stats")
@require_admin_session
def api_dashboard_stats():
    return jsonify({"success": True, "stats": dashboard_stats()}), 200
