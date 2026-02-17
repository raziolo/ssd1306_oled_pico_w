from ui.base import Rect, ScaledText, Template, Text, View


def create_message_view():
    root = Template([
        Rect(0, 0, 128, 10, fill=True),
        Text("MESSAGE", 42, 1, color=0),
        Rect(4, 14, 120, 30, fill=False),
        Text("{{ message_text }}", 8, 18, w=112, scroll_speed=12),
        ScaledText("{{ message_status }}", 8, 37, w=112, scale=0.75),
        Rect(0, 52, 128, 12, fill=False),
        Text("B:History HoldB:Live {{ message_timestamp_text }}", 2, 54, w=124, scroll_speed=12),
    ])
    return View("message", root)
