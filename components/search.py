from __future__ import annotations

from reactpy import component, html


@component
def SearchBar(search_value, on_change, on_clear):
    def handle_change(event):
        on_change(event["target"]["value"])

    return html.section(
        {"class": "card-panel search-panel"},
        html.div(
            {"class": "section-heading"},
            html.div(
                None,
                html.span({"class": "eyebrow"}, "Search"),
                html.h2("Find Students Fast"),
            ),
            html.p("Search by student ID, name, department, or year."),
        ),
        html.div(
            {"class": "search-row"},
            html.input(
                {
                    "type": "text",
                    "value": search_value,
                    "placeholder": "Search students...",
                    "on_change": handle_change,
                }
            ),
            html.button({"class": "secondary-button", "on_click": on_clear}, "Clear"),
        ),
    )
