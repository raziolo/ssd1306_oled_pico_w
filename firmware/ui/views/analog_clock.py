from ui.base import Template, Circle, Hand, View, Text

def create_analog_clock_view():
    """Factory for the analog clock view."""
    cx, cy = 64, 32
    root = Template([
        # Outer ring
        Circle(cx, cy, 30),
        # Hour marks (simplified as small circles)
        Circle(cx, cy-26, 1, fill=True), # 12
        Circle(cx+26, cy, 1, fill=True), # 3
        Circle(cx, cy+26, 1, fill=True), # 6
        Circle(cx-26, cy, 1, fill=True), # 9
        
        # Hands
        Hand(cx, cy, 15, "hours", max_val=12),   # Hour hand
        Hand(cx, cy, 22, "minutes", max_val=60), # Minute hand
        Hand(cx, cy, 26, "seconds", max_val=60), # Second hand
        
        # Center dot
        Circle(cx, cy, 2, fill=True),
        
        Text("{{ time }}", 85, 55)
    ])
    return View("analog_clock", root)
