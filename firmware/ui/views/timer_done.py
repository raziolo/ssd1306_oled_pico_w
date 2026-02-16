import time

from ui.base import Component, Rect, ScaledText, Template, Text, View


class AnimatedBell(Component):
    """Simple animated bell-like icon with ringing marks."""
    def __init__(self, x=0, y=0):
        super().__init__(x, y)
        self.last_phase = -1

    def draw(self, display, offset_x=0, offset_y=0, state={}):
        x = self.x + offset_x
        y = self.y + offset_y
        if hasattr(state, "animating"):
            state.animating = True

        phase = (time.ticks_ms() // 220) % 4
        if phase != self.last_phase:
            self.last_phase = phase
            if hasattr(state, "dirty"):
                state.dirty = True

        # Bell body
        display.rect(x + 5, y + 3, 14, 12, 1)
        display.fill_rect(x + 9, y + 15, 6, 2, 1)
        display.pixel(x + 12, y + 17, 1)

        # Ring lines animation
        if phase in (0, 2):
            display.line(x + 1, y + 6, x + 3, y + 8, 1)
            display.line(x + 23, y + 6, x + 21, y + 8, 1)
        if phase in (1, 3):
            display.line(x + 0, y + 3, x + 3, y + 6, 1)
            display.line(x + 24, y + 3, x + 21, y + 6, 1)


def create_timer_done_view():
    """Factory for blocking timer-finished alert view."""
    root = Template([
        Rect(0, 0, 128, 64, fill=False),
        Rect(0, 0, 128, 10, fill=True),
        Text("TIMER ALERT", 25, 1, color=0),
        AnimatedBell(50, 13),
        ScaledText("TIME UP", 20, 34, scale=1.4),
        Rect(0, 54, 128, 10, fill=False),
        Text("Press B to dismiss", 10, 56, w=108),
    ])
    return View("timer_done", root)
