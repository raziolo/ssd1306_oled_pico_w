from ui.base import ProgressBar, Rect, ScaledText, Template, Text, View


def create_timer_running_view():
    """Factory for active timer view with large countdown focus."""
    root = Template([
        Rect(0, 0, 128, 64, fill=False),
        Rect(0, 0, 128, 10, fill=True),
        Text("TIMER RUNNING", 18, 1, color=0),
        ScaledText("{{ timer_label }}", 7, 18, scale=1.8),
        ProgressBar(8, 42, 112, 8, "timer_progress"),
        Rect(0, 54, 128, 10, fill=False),
        Text("HoldA:Stop  A+B:Cycle  Bx2:Menu", 2, 56, w=96, scroll_speed=18),
    ])
    return View("timer_running", root)
