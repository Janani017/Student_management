from __future__ import annotations

from reactpy import component, html


@component
def StudentTable(
    students,
    on_edit,
    on_delete_request,
    loading=False,
    page=1,
    total_pages=1,
    on_prev=None,
    on_next=None,
    on_sort=None,
):
    table_body = []
    if students:
        for student in students:
            table_body.append(
                html.tr(
                    {"key": student["id"]},
                    html.td(student["student_id"]),
                    html.td(student["name"]),
                    html.td(student["department"]),
                    html.td(student["year"]),
                    html.td(student["email"]),
                    html.td(student["phone"]),
                    html.td(
                        {"class": "table-actions"},
                        html.button(
                            {"class": "link-button", "on_click": lambda event, item=student: on_edit(item)},
                            "Edit",
                        ),
                        html.button(
                            {
                                "class": "danger-button",
                                "on_click": lambda event, item=student: on_delete_request(item),
                            },
                            "Delete",
                        ),
                    ),
                )
            )
    else:
        table_body.append(
            html.tr(
                html.td(
                    {"colSpan": "8", "class": "empty-state-cell"},
                    "No Records Found",
                )
            )
        )

    def sort_button(field_name, label):
        return html.button(
            {"class": "link-button sort-button", "on_click": on_sort(field_name) if on_sort else (lambda event: None)},
            label,
        )

    return html.section(
        {"class": "card-panel"},
        html.div(
            {"class": "section-heading row-between"},
            html.div(
                None,
                html.span({"class": "eyebrow"}, "Records"),
                html.h2("Student Table"),
            ),
            html.div(
                {"class": "pagination"},
                html.button({"class": "secondary-button", "disabled": loading or page <= 1, "on_click": on_prev or (lambda event: None)}, "Previous"),
                html.span({"class": "page-chip"}, f"Page {page} of {total_pages}"),
                html.button(
                    {"class": "secondary-button", "disabled": loading or page >= total_pages, "on_click": on_next or (lambda event: None)},
                    "Next",
                ),
            ),
        ),
        html.div(
            {"class": "table-wrap"},
            html.table(
                {"class": "student-table"},
                html.thead(
                    html.tr(
                        html.th(sort_button("student_id", "Student ID")),
                        html.th(sort_button("name", "Name")),
                        html.th(sort_button("department", "Department")),
                        html.th(sort_button("year", "Year")),
                        html.th("Email"),
                        html.th("Phone"),
                        html.th("Actions"),
                    )
                ),
                html.tbody(*table_body),
            ),
        ),
    )
