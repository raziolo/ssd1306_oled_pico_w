from ui.base import Template, Rect, Text, Icon, View, ICONS

def create_dashboard_view():
    """Factory for the dashboard view."""
    root = Template([
        # Header
        Rect(0, 0, 128, 12, fill=True),
        Text("{{ title }}", 2, 2, color=0),
        Icon(ICONS["wifi"], 115, 2, 8, 8, color=0),
        
        # Body
        Text("Time: {{ time }}", 5, 15),
        Text("Mem:  {{ free_mem }}", 5, 25),
        Text("Stat: {{ system_status }}", 5, 35),
        Text("Msg:  Welcome to the Raspberry Pi Pico W SSD1306 Dashboard! Enjoy your stay.", 5, 45, w=118),
        
        # Footer
        Rect(0, 52, 128, 12, fill=False),
        Icon(ICONS["calendar"], 4, 54, 8, 8),
        Text("{{ date }}", 15, 54),
    ])
    return View("dashboard", root)
