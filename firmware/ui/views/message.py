import time

from ui.base import Component, Rect, ScaledText, Template, Text, View


class VerticalMessageText(Component):
    """Vertical smooth scroller for long message text with width clipping."""
    def __init__(self, text_key, x, y, w, h):
        super().__init__(x, y)
        self.text_key = text_key
        self.w = w
        self.h = h
        self.line_h = 8
        self.base_interval_ms = 70
        self.boost_interval_ms = 35
        self.gap_px = 14
        self.scroll_px = 0
        self.last_update = 0
        self._last_text = ""
        self._cached_lines = [""]

    def _wrap_lines(self, text):
        max_chars = max(1, self.w // 8)
        raw_words = str(text).replace("\n", " ").split(" ")
        words = [w for w in raw_words if w != ""]
        if not words:
            return [""]

        lines = []
        current = ""
        for word in words:
            while len(word) > max_chars:
                if current:
                    lines.append(current)
                    current = ""
                lines.append(word[:max_chars])
                word = word[max_chars:]

            candidate = word if not current else "{} {}".format(current, word)
            if len(candidate) <= max_chars:
                current = candidate
            else:
                lines.append(current)
                current = word

        if current:
            lines.append(current)
        return lines

    def draw(self, display, offset_x=0, offset_y=0, state={}):
        text = state.get(self.text_key, "")
        if text != self._last_text:
            self._last_text = text
            self._cached_lines = self._wrap_lines(text)
            self.scroll_px = 0

        lines = self._cached_lines
        content_h = len(lines) * self.line_h
        draw_x = self.x + offset_x
        draw_y = self.y + offset_y

        # Draw static when everything fits in the box height.
        if content_h <= self.h:
            for i, line in enumerate(lines):
                y = draw_y + i * self.line_h
                if y + self.line_h <= draw_y + self.h:
                    display.text(line, draw_x, y, 1)
            return

        if hasattr(state, "animating"):
            state.animating = True

        now = time.ticks_ms()
        boost_until = state.get("message_scroll_boost_until", 0)
        boosted = time.ticks_diff(boost_until, now) > 0
        interval = self.boost_interval_ms if boosted else self.base_interval_ms
        if time.ticks_diff(now, self.last_update) >= interval:
            self.scroll_px += 1
            cycle_h = content_h + self.gap_px
            if self.scroll_px >= cycle_h:
                self.scroll_px = 0
            self.last_update = now
            if hasattr(state, "dirty"):
                state.dirty = True

        cycle_h = content_h + self.gap_px
        # Draw two copies to create a continuous loop with a small gap.
        for i, line in enumerate(lines):
            base_y = draw_y + i * self.line_h - self.scroll_px
            for y in (base_y, base_y + cycle_h):
                if y + self.line_h <= draw_y or y >= draw_y + self.h:
                    continue
                display.text(line, draw_x, y, 1)


def create_message_view():
    root = Template([
        Rect(0, 0, 128, 10, fill=True),
        Text("MESSAGE", 42, 1, color=0),
        Rect(4, 12, 120, 34, fill=False),
        VerticalMessageText("message_text", 8, 15, 112, 28),
        ScaledText("{{ message_status }}", 8, 46, w=112, scale=0.75),
        Rect(0, 52, 128, 12, fill=False),
        Text("B:History HoldB:Live {{ message_timestamp_text }}", 2, 54, w=124, scroll_speed=12),
    ])
    return View("message", root)
