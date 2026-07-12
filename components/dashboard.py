from __future__ import annotations

from reactpy import component, html, hooks

from components.add_student import AddStudentForm
from components.login import LoginComponent
from components.search import SearchBar
from components.update_student import AlertBox
from components.view_students import StudentTable
from services import (
    authenticate_admin,
    create_student,
    dashboard_stats,
    delete_student,
    list_students,
    require_admin_session,
    session_is_authenticated,
    session_login,
    session_logout,
    session_username,
    update_student,
)


@component
def DashboardApp():
    authenticated, set_authenticated = hooks.use_state(lambda: session_is_authenticated())
    active_view, set_active_view = hooks.use_state("dashboard")
    students, set_students = hooks.use_state([])
    stats, set_stats = hooks.use_state(lambda: dashboard_stats())
    search_query, set_search_query = hooks.use_state("")
    page, set_page = hooks.use_state(1)
    total_pages, set_total_pages = hooks.use_state(1)
    selected_student, set_selected_student = hooks.use_state({})
    pending_delete, set_pending_delete = hooks.use_state({})
    message_state, set_message_state = hooks.use_state(("", "info"))
    form_errors, set_form_errors = hooks.use_state({})
    loading, set_loading = hooks.use_state(False)
    sort_by, set_sort_by = hooks.use_state("id")
    sort_order, set_sort_order = hooks.use_state("desc")

    def set_message(message, kind="info"):
        set_message_state((message, kind))

    def load_students(target_page=None):
        if not authenticated:
            return
        set_loading(True)
        try:
            payload = list_students(
                search=search_query,
                page=target_page or page,
                per_page=8,
                sort_by=sort_by,
                sort_order=sort_order,
            )
            set_students(payload["items"])
            set_page(payload["page"])
            set_total_pages(payload["total_pages"])
            set_stats(dashboard_stats())
        finally:
            set_loading(False)

    hooks.use_effect(load_students, [authenticated, search_query, page, sort_by, sort_order])

    def after_login(username):
        session_login(username)
        set_authenticated(True)
        set_active_view("dashboard")
        set_message(f"Welcome back, {username}.", "success")

    def handle_logout(event):
        del event
        session_logout()
        set_authenticated(False)
        set_active_view("dashboard")
        set_students([])
        set_selected_student({})
        set_pending_delete({})
        set_message("Logged out successfully.", "success")

    def open_add_form(event=None):
        del event
        set_selected_student({})
        set_form_errors({})
        set_active_view("add")

    def open_dashboard(event=None):
        del event
        set_active_view("dashboard")

    def open_search(event=None):
        del event
        set_active_view("search")

    def open_view(event=None):
        del event
        set_active_view("view")

    def handle_search_change(value):
        set_search_query(value)
        set_page(1)

    def clear_search(event=None):
        del event
        set_search_query("")
        set_page(1)

    def handle_sort(field_name):
        def _handler(event):
            del event
            if sort_by == field_name:
                set_sort_order("asc" if sort_order == "desc" else "desc")
            else:
                set_sort_by(field_name)
                set_sort_order("asc")
            set_page(1)

        return _handler

    def handle_student_submit(payload):
        set_loading(True)
        try:
            if payload.get("id"):
                result, status_code = update_student(int(payload["id"]), payload)
            else:
                result, status_code = create_student(payload)

            if status_code >= 400:
                set_form_errors(result.get("errors", {}))
                set_message(result.get("message", "Unable to save record."), "error")
                return

            set_form_errors({})
            set_selected_student({})
            set_active_view("view")
            set_message(result.get("message", "Saved successfully."), "success")
            load_students(1)
        finally:
            set_loading(False)

    def request_delete(student):
        set_pending_delete(student)
        set_message(f"Confirm deletion for {student['name']} ({student['student_id']}).", "warning")

    def confirm_delete(event):
        del event
        if not pending_delete:
            return
        result, status_code = delete_student(pending_delete["id"])
        if status_code >= 400:
            set_message(result.get("message", "Unable to delete record."), "error")
            return
        set_pending_delete({})
        set_message(result.get("message", "Student deleted."), "success")
        load_students(1)

    def cancel_delete(event):
        del event
        set_pending_delete({})
        set_message("Delete cancelled.", "info")

    def handle_edit(student):
        set_selected_student(student)
        set_form_errors({})
        set_active_view("add")

    def cancel_form(event=None):
        del event
        set_selected_student({})
        set_form_errors({})
        set_active_view("dashboard")

    if not authenticated:
        return html.main(
            {"class": "app-shell auth-shell"},
            AlertBox(message_state),
            LoginComponent(on_success=after_login, set_message=set_message),
        )

    sidebar_items = html.nav(
        {"class": "sidebar-nav"},
        html.button({"class": "nav-card active" if active_view == "dashboard" else "nav-card", "on_click": open_dashboard}, "Dashboard"),
        html.button({"class": "nav-card active" if active_view == "add" else "nav-card", "on_click": open_add_form}, "Add Student"),
        html.button({"class": "nav-card active" if active_view == "view" else "nav-card", "on_click": open_view}, "View Students"),
        html.button({"class": "nav-card active" if active_view == "search" else "nav-card", "on_click": open_search}, "Search Student"),
        html.button({"class": "nav-card danger", "on_click": handle_logout}, "Logout"),
    )

    dashboard_cards = html.section(
        {"class": "stats-grid"},
        html.article({"class": "stat-card"}, html.span("Total Students"), html.strong(str(stats.get("total_students", 0)))),
        html.article({"class": "stat-card"}, html.span("Departments"), html.strong(str(stats.get("departments", 0)))),
        html.article({"class": "stat-card"}, html.span("Logged In"), html.strong(session_username())),
        html.article({"class": "stat-card"}, html.span("Current View"), html.strong(active_view.title())),
    )

    delete_banner = None
    if pending_delete:
        delete_banner = html.section(
            {"class": "card-panel"},
            html.div(
                {"class": "section-heading row-between"},
                html.div(
                    None,
                    html.span({"class": "eyebrow"}, "Confirmation Required"),
                    html.h2("Delete Student Record"),
                ),
                html.p(f"You are about to delete {pending_delete['name']} ({pending_delete['student_id']})."),
            ),
            html.div(
                {"class": "action-row"},
                html.button({"class": "danger-button", "on_click": confirm_delete}, "Yes, Delete"),
                html.button({"class": "secondary-button", "on_click": cancel_delete}, "Cancel"),
            ),
        )

    content = []
    if active_view == "dashboard":
        content.extend(
            [
                html.section(
                    {"class": "hero-panel card-panel"},
                    html.div(
                        {"class": "hero-copy"},
                        html.span({"class": "eyebrow"}, "Welcome"),
                        html.h1("Student Record Management Dashboard"),
                        html.p("Track student records, search quickly, and keep your SQLite database current."),
                        html.div(
                            {"class": "action-row"},
                            html.button({"class": "primary-button", "on_click": open_add_form}, "Add Student"),
                            html.button({"class": "secondary-button", "on_click": open_view}, "View Students"),
                        ),
                    ),
                ),
                dashboard_cards,
                SearchBar(search_value=search_query, on_change=handle_search_change, on_clear=clear_search),
                StudentTable(
                    students=students,
                    on_edit=handle_edit,
                    on_delete_request=request_delete,
                    loading=loading,
                    page=page,
                    total_pages=total_pages,
                    on_prev=lambda event: set_page(max(1, page - 1)),
                    on_next=lambda event: set_page(min(total_pages, page + 1)),
                    on_sort=handle_sort,
                ),
            ]
        )
    elif active_view == "add":
        content.append(
            AddStudentForm(
                on_submit=handle_student_submit,
                loading=loading,
                form_errors=form_errors,
                selected_student=selected_student,
                on_cancel=cancel_form,
            )
        )
    elif active_view == "search":
        content.extend(
            [
                SearchBar(search_value=search_query, on_change=handle_search_change, on_clear=clear_search),
                StudentTable(
                    students=students,
                    on_edit=handle_edit,
                    on_delete_request=request_delete,
                    loading=loading,
                    page=page,
                    total_pages=total_pages,
                    on_prev=lambda event: set_page(max(1, page - 1)),
                    on_next=lambda event: set_page(min(total_pages, page + 1)),
                    on_sort=handle_sort,
                ),
            ]
        )
    else:
        content.extend(
            [
                dashboard_cards,
                html.div(
                    {"class": "quick-actions card-panel"},
                    html.h2("Quick Actions"),
                    html.div(
                        {"class": "action-grid"},
                        html.button({"class": "primary-button", "on_click": open_add_form}, "Add Student"),
                        html.button({"class": "secondary-button", "on_click": open_view}, "View Students"),
                        html.button({"class": "secondary-button", "on_click": open_search}, "Search Student"),
                    ),
                ),
                SearchBar(search_value=search_query, on_change=handle_search_change, on_clear=clear_search),
                StudentTable(
                    students=students,
                    on_edit=handle_edit,
                    on_delete_request=request_delete,
                    loading=loading,
                    page=page,
                    total_pages=total_pages,
                    on_prev=lambda event: set_page(max(1, page - 1)),
                    on_next=lambda event: set_page(min(total_pages, page + 1)),
                    on_sort=handle_sort,
                ),
            ]
        )

    return html.main(
        {"class": "app-shell"},
        html.aside(
            {"class": "sidebar"},
            html.div(
                {"class": "brand-block"},
                html.div({"class": "brand-mark"}, "SR"),
                html.div(
                    None,
                    html.h2("Student Records"),
                    html.span("Management System"),
                ),
            ),
            sidebar_items,
        ),
        html.section(
            {"class": "main-panel"},
            AlertBox(message_state),
            html.header(
                {"class": "topbar"},
                html.div(
                    None,
                    html.span({"class": "eyebrow"}, "Admin Portal"),
                    html.h1(f"Hello, {session_username()}"),
                ),
                html.div(
                    {"class": "topbar-meta"},
                    html.span(f"Total Students: {stats.get('total_students', 0)}"),
                    html.span(f"Departments: {stats.get('departments', 0)}"),
                ),
            ),
            *( [delete_banner] if delete_banner is not None else [] ),
            *content,
        ),
    )
