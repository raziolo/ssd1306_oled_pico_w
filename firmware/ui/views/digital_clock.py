from ui.base import Template, ScaledText, Rect, Text, View

def create_digital_clock_view():
    """Factory for a large digital clock view."""
    root = Template([
        Rect(0, 0, 128, 64, fill=False),
        # Large time in center
        ScaledText("{{ time }}", 5, 20, scale=1.8),
        # Date at bottom
        Text("{{ date }}", 35, 52)
    ])
    return View("digital_clock", root)
