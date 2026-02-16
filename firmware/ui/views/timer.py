from ui.base import Template, ScaledText, ProgressBar, Text, View, Rect

class TimerDigit(Text):
    """Timer digit with selection highlight for editing."""
    def __init__(self, text, x, y, field_id, scale=1.5):
        super().__init__(text, x, y)
        self.field_id = field_id
        self.scale = scale

    def draw(self, display, offset_x=0, offset_y=0, state={}):
        active_field = state.get("timer_edit_field", 0)
        is_editing = (active_field == self.field_id)
        
        # We use ScaledText-like drawing logic but simpler here for the view
        # Actually, let's just use Text for now but with a box if editing
        if is_editing:
            display.fill_rect(self.x + offset_x - 2, self.y + offset_y - 2, 20, 12, 1)
            self.color = 0
        else:
            self.color = 1
            
        super().draw(display, offset_x, offset_y, state)

def create_timer_view():
    """Factory for the real-time timer view."""
    root = Template([
        Rect(0, 0, 128, 64, fill=False),
        Text("TIMER", 50, 5),
        
        # Displaying HH:MM:SS
        TimerDigit("{{ timer_set_h }}", 25, 25, 1),
        Text(":", 42, 25),
        TimerDigit("{{ timer_set_m }}", 50, 25, 2),
        Text(":", 67, 25),
        TimerDigit("{{ timer_set_s }}", 75, 25, 3),
        
        # Status/Label
        Text("Rem: {{ timer_label }}", 20, 40),
        
        ProgressBar(10, 54, 108, 8, "timer_progress")
    ])
    return View("timer", root)
