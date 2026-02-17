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
            line = "{} {}".format(_clip(item.get("message", ""), 9), _clip(item.get("human", ""), 7))
            row_y = self.y + offset_y + row * self.row_h

            if idx == selected:
                display.fill_rect(self.x + offset_x, row_y, 128, self.row_h, 1)
                display.text(">", self.x + offset_x + 2, row_y + 1, 0)
                display.text(line, self.x + offset_x + 12, row_y + 1, 0)
            else:
                display.text(" ", self.x + offset_x + 2, row_y + 1, 1)
                display.text(line, self.x + offset_x + 12, row_y + 1, 1)


def create_message_history_view():
    root = Template([
        Rect(0, 0, 128, 10, fill=True),
        Text("MESSAGE HISTORY", 14, 1, color=0),
        HistoryList(y=12),
        Rect(0, 54, 128, 10, fill=False),
        ScaledText("A:Next  B:Pick  A+B:Back", 2, 56, scale=0.75),
    ])
    return View("message_history", root)
