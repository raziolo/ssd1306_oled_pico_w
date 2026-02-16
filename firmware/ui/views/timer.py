from ui.base import Component, ProgressBar, Rect, Template, Text, View


class TimerFields(Component):
    """Draw HH:MM:SS editable preset with per-field highlight and zero-padding."""
    def __init__(self, x=0, y=0):
        super().__init__(x, y)

    def draw(self, display, offset_x=0, offset_y=0, state={}):
        values = [
            state.get("timer_set_h", 0),
            state.get("timer_set_m", 0),
            state.get("timer_set_s", 0),
        ]
        active = state.get("timer_edit_field", 0)
        starts = [self.x + 18, self.x + 54, self.x + 90]

        for i, start_x in enumerate(starts):
            field_id = i + 1
            txt = "{:02d}".format(values[i])
            if active == field_id:
                display.fill_rect(offset_x + start_x - 3, offset_y + self.y - 2, 22, 12, 1)
                display.text(txt, offset_x + start_x, offset_y + self.y, 0)
            else:
                display.rect(offset_x + start_x - 3, offset_y + self.y - 2, 22, 12, 1)
                display.text(txt, offset_x + start_x, offset_y + self.y, 1)

        display.text(":", offset_x + self.x + 44, offset_y + self.y, 1)
        display.text(":", offset_x + self.x + 80, offset_y + self.y, 1)


class TimerModeText(Component):
    """Shows current editing focus and run state."""
    def __init__(self, x=0, y=0):
        super().__init__(x, y)

    def draw(self, display, offset_x=0, offset_y=0, state={}):
        field = state.get("timer_edit_field", 0)
        active = state.get("timer_active", False)
        names = ["NONE", "HOURS", "MINUTES", "SECONDS"]
        mode = names[field] if field < len(names) else "NONE"
        status = "RUN" if active else "READY"
        display.text("Mode:{}  {}".format(mode, status), offset_x + self.x, offset_y + self.y, 1)


class TimerHints(Component):
    """Compact usage hints for timer controls."""
    def __init__(self, x=0, y=0):
        super().__init__(x, y)
        # Use Text primitive to keep built-in scrolling behavior for long hints.
        self.idle_text = Text("A:Field  B:+/++  HoldB:Reset  HoldA:Start", x, y, w=124, scroll_speed=20)
        self.run_text = Text("HoldA:Stop  A+B:Cycle  Bx2:Menu  Timer view in cycle while active", x, y, w=124, scroll_speed=20)

    def draw(self, display, offset_x=0, offset_y=0, state={}):
        active = state.get("timer_active", False)
        if active:
            self.run_text.draw(display, offset_x, offset_y, state)
        else:
            self.idle_text.draw(display, offset_x, offset_y, state)


def create_timer_view():
    """Factory for an improved timer view."""
    root = Template([
        Rect(0, 0, 128, 64, fill=False),
        Rect(0, 0, 128, 10, fill=True),
        Text("COUNTDOWN TIMER", 8, 1, color=0),
        TimerFields(y=14),
        TimerModeText(4, 29),
        Text("Left {{ timer_label }}", 20, 38),
        ProgressBar(8, 46, 112, 7, "timer_progress"),
        Rect(0, 54, 128, 10, fill=False),
        TimerHints(2, 56),
    ])
    return View("timer", root)
