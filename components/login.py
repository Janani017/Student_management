from __future__ import annotations

from reactpy import component, html, hooks

from services import authenticate_admin


@component
def LoginComponent(on_success, set_message):
    username, set_username = hooks.use_state("")
    password, set_password = hooks.use_state("")
    is_submitting, set_is_submitting = hooks.use_state(False)

    def handle_username_change(event):
        set_username(event["target"]["value"])

    def handle_password_change(event):
        set_password(event["target"]["value"])

    def handle_login(event):
        del event
        if not username.strip() or not password.strip():
            set_message("Please enter both username and password.", "error")
            return

        set_is_submitting(True)
        try:
            result, _ = authenticate_admin(username.strip(), password.strip())
            if result.get("success"):
                on_success(username.strip())
                set_message(result.get("message", "Login successful."), "success")
            else:
                set_message(result.get("message", "Invalid login."), "error")
        finally:
            set_is_submitting(False)

    return html.section(
        {"class": "auth-panel card-panel"},
        html.div(
            {"class": "auth-copy"},
            html.span({"class": "eyebrow"}, "Student Record Management"),
            html.h1("Administrator Login"),
            html.p(
                "Use the secure dashboard to manage student records, search data, and keep the database organized."
            ),
            html.div(
                {"class": "credential-note"},
                html.strong("Default demo credentials:"),
                html.span(" admin / admin123"),
            ),
        ),
        html.div(
            {"class": "auth-form"},
            html.div(
                {"class": "field"},
                html.label({"for": "login-username"}, "Username"),
                html.input(
                    {
                        "id": "login-username",
                        "type": "text",
                        "value": username,
                        "placeholder": "Enter admin username",
                        "on_change": handle_username_change,
                    }
                ),
            ),
            html.div(
                {"class": "field"},
                html.label({"for": "login-password"}, "Password"),
                html.input(
                    {
                        "id": "login-password",
                        "type": "password",
                        "value": password,
                        "placeholder": "Enter password",
                        "on_change": handle_password_change,
                    }
                ),
            ),
            html.button(
                {"class": "primary-button full-width", "on_click": handle_login, "disabled": is_submitting},
                "Signing in..." if is_submitting else "Login",
            ),
        ),
    )
