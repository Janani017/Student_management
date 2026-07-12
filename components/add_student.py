from __future__ import annotations

from reactpy import component, html, hooks


STUDENT_FIELDS = (
    ("student_id", "Student ID", "text", "Enter unique student id"),
    ("name", "Name", "text", "Enter student name"),
    ("gender", "Gender", "text", "Enter gender"),
    ("age", "Age", "number", "16 to 40"),
    ("department", "Department", "text", "Enter department"),
    ("year", "Year", "text", "Enter academic year"),
    ("section", "Section", "text", "Enter section"),
    ("email", "Email", "email", "Enter email address"),
    ("phone", "Phone", "tel", "10 digit phone number"),
    ("address", "Address", "text", "Enter address"),
)


def blank_form() -> dict[str, str]:
    return {key: "" for key, *_ in STUDENT_FIELDS}


@component
def AddStudentForm(on_submit, loading=False, form_errors=None, selected_student=None, on_cancel=None):
    form_errors = form_errors or {}
    selected_student = selected_student or {}

    form_state, set_form_state = hooks.use_state(blank_form())

    def sync_form():
        set_form_state(
            {
                key: str(selected_student.get(key, ""))
                for key, *_ in STUDENT_FIELDS
            }
        )

    hooks.use_effect(sync_form, [selected_student.get("id")])

    def handle_change(field_name):
        def _handler(event):
            next_value = event["target"]["value"]
            set_form_state({**form_state, field_name: next_value})

        return _handler

    def submit_form(event):
        del event
        payload = {field_name: form_state[field_name].strip() for field_name, *_ in STUDENT_FIELDS}
        if selected_student.get("id") is not None:
            payload["id"] = selected_student["id"]
        on_submit(payload)

    def clear_form(event):
        del event
        set_form_state(blank_form())
        if on_cancel is not None:
            on_cancel()

    return html.section(
        {"class": "card-panel"},
        html.div(
            {"class": "section-heading"},
            html.div(
                None,
                html.span({"class": "eyebrow"}, "Registration"),
                html.h2("Add or Update Student"),
            ),
            html.p("Maintain a clean, validated record for each student in the database."),
        ),
        html.div(
            {"class": "student-form-grid"},
            *[
                html.div(
                    {"class": f"field {'field-error' if form_errors.get(key) else ''}".strip()},
                    html.label({"for": f"student-{key}"}, label),
                    html.input(
                        {
                            "id": f"student-{key}",
                            "type": input_type,
                            "value": form_state[key],
                            "placeholder": placeholder,
                            "on_change": handle_change(key),
                        }
                    ),
                    html.span({"class": "field-error-text"}, form_errors.get(key, "")),
                )
                for key, label, input_type, placeholder in STUDENT_FIELDS
            ],
        ),
        html.div(
            {"class": "action-row"},
            html.button(
                {"class": "primary-button", "on_click": submit_form, "disabled": loading},
                "Updating..." if selected_student.get("id") is not None and loading else "Save Student",
            ),
            html.button(
                {"class": "secondary-button", "on_click": clear_form},
                "Clear Form",
            ),
        ),
    )
