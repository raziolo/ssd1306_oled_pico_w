import time

from ui.base import Component, Rect, ScaledText, Template, Text, View


def _clip(s, n):
    if s is None:
        return ""
    txt = str(s)
    if len(txt) <= n:
        return txt
    return txt[: max(0, n - 3)] + "..."


class HistoryList(Component):
    def __init__(self, x=0, y=0, rows=4, row_h=10):
        super().__init__(x, y)
        self.rows = rows
        self.row_h = row_h

    def draw(self, display, offset_x=0, offset_y=0, state={}):
        items = state.get("history_items", [])
        selected = state.get("history_index", 0)

        if not items:
            display.text("No history yet", self.x + offset_x + 8, self.y + offset_y + 12, 1)
            return

        if selected < 0:
            selected = 0
        if selected >= len(items):
            selected = len(items) - 1

        page_start = (selected // self.rows) * self.rows
        page = (selected // self.rows) + 1
        pages = (len(items) + self.rows - 1) // self.rows
        display.text("{}/{}".format(page, pages), self.x + offset_x + 102, 1, 0)

        for row in range(self.rows):
            idx = page_start + row
            if idx >= len(items):
                break

            item = items[idx]
            line = _clip(item.get("message", ""), 14)
            row_y = self.y + offset_y + row * self.row_h

            if idx == selected:
                display.fill_rect(self.x + offset_x, row_y, 128, self.row_h, 1)
                display.text(">", self.x + offset_x + 2, row_y + 1, 0)
                display.text(line, self.x + offset_x + 12, row_y + 1, 0)
            else:
                display.text(" ", self.x + offset_x + 2, row_y + 1, 1)
                display.text(line, self.x + offset_x + 12, row_y + 1, 1)


class SelectedTimeTicker(Component):
    """Scroll only the selected item's relative time label."""
    def __init__(self, x=2, y=54, w=124, scroll_speed=18):
        super().__init__(x, y)
        self.w = w
        self.scroll_speed = scroll_speed
        self.scroll_pos = 0
        self.last_update = 0
        self._last_text = ""

    def draw(self, display, offset_x=0, offset_y=0, state={}):
        items = state.get("history_items", [])
        idx = state.get("history_index", 0)
        if not items:
            text = "A:Next  B:Pick  A+B:Back"
        else:
            if idx < 0:
                idx = 0
            if idx >= len(items):
                idx = len(items) - 1
            human = items[idx].get("human", "unknown")
            text = "When: {}".format(human)

        if text != self._last_text:
            self.scroll_pos = 0
            self._last_text = text

        draw_x = self.x + offset_x
        draw_y = self.y + offset_y
        text_w = len(text) * 8

        if text_w <= self.w:
            display.text(text, draw_x, draw_y, 1)
            return

        if hasattr(state, "animating"):
            state.animating = True
        now = time.ticks_ms()
        if time.ticks_diff(now, self.last_update) > self.scroll_speed:
            self.scroll_pos = (self.scroll_pos + 1) % (text_w + 20)
            self.last_update = now
            if hasattr(state, "dirty"):
                state.dirty = True

        display.text(text, draw_x - self.scroll_pos, draw_y, 1)
        if self.scroll_pos > 20:
            display.text(text, draw_x + (text_w + 20) - self.scroll_pos, draw_y, 1)


def create_message_history_view():
    root = Template([
        Rect(0, 0, 128, 10, fill=True),
        ScaledText("MESSAGE HISTORY", 24, 1, scale=0.75, color=0),
        HistoryList(y=12),
        Rect(0, 54, 128, 10, fill=False),
        SelectedTimeTicker(2, 56, 124, scroll_speed=14),
    ])
    return View("message_history", root)
