from __future__ import annotations

from reactpy import component, html


@component
def AlertBox(message_state):
    message, kind = message_state
    if not message:
        return html.div({})
    return html.div({"class": f"alert-box {kind}"}, message)
