from ui.base import Template, Rect, Text, ScaledText, View, ICONS, Icon

class SettingItem(Template):
    """A list item for settings with selection state."""
    def __init__(self, index, label, value_key, x=2, y=0):
        self.index = index
        self.label = label
        self.value_key = value_key
        # Base components
        # Use ScaledText for smaller font (scale 0.75 -> ~6px height)
        self.txt_label = ScaledText(label, 12, 2, scale=0.75) 
        self.txt_value = ScaledText("{{ " + value_key + " }}", 80, 2, scale=0.75)
        
        super().__init__([self.txt_label, self.txt_value], x, y)

    def draw(self, display, offset_x=0, offset_y=0, state={}):
        curr_idx = state.get("settings_index", 0)
        is_selected = (curr_idx == self.index)
        is_editing = state.get("settings_edit_mode", False)
        
        # Draw background if selected
        if is_selected:
            color = 1
            # Height 8px for denser list (more rows).
            display.fill_rect(self.x + offset_x - 1, self.y + offset_y, 126, 8, 1)
            self.txt_label.color = 0
            self.txt_value.color = 0
            
            # If editing, draw a small blinking cursor or double border
            if is_editing:
                 display.rect(self.x + offset_x - 2, self.y + offset_y - 1, 128, 12, 1)
        else:
            self.txt_label.color = 1
            self.txt_value.color = 1

        super().draw(display, offset_x, offset_y, state)


class ActionItem(Template):
    """Selectable row without a value field (e.g. Exit)."""
    def __init__(self, index, label, x=2, y=0):
        self.index = index
        self.txt_label = ScaledText(label, 12, 2, scale=0.75)
        super().__init__([self.txt_label], x, y)

    def draw(self, display, offset_x=0, offset_y=0, state={}):
        curr_idx = state.get("settings_index", 0)
        is_selected = (curr_idx == self.index)

        if is_selected:
            display.fill_rect(self.x + offset_x - 1, self.y + offset_y, 126, 8, 1)
            self.txt_label.color = 0
        else:
            self.txt_label.color = 1

        super().draw(display, offset_x, offset_y, state)

def create_settings_view():
    """Factory for the settings view."""
    root = Template([
        # Header
        Rect(0, 0, 128, 10, fill=True),
        Text("SYSTEM SETTINGS", 10, 1, color=0),
        
        # List of items (10px spacing, starting at y=12)
        SettingItem(0, "Time Format", "time_format", y=12),
        SettingItem(1, "Time Zone", "timezone_offset", y=20),
        SettingItem(2, "Brightness", "brightness", y=28),
        SettingItem(3, "Auto Cycle", "auto_cycle", y=36),
        SettingItem(4, "Cycle Time", "cycle_interval_display", y=44),
        ActionItem(5, "Exit Settings", y=52),
    ])
    return View("settings", root)
