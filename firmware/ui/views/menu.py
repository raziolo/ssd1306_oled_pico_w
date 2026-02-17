from ui.base import Component, Rect, Text, ScaledText, Template, View
from ui.menu_config import MENU_ITEMS


class MenuList(Component):
    """Paged list menu that highlights the selected item."""
    def __init__(self, items, x=0, y=0, rows=4, row_h=10):
        super().__init__(x, y)
        self.items = items
        self.rows = rows
        self.row_h = row_h

    def draw(self, display, offset_x=0, offset_y=0, state={}):
        selected = state.get("menu_index", 0)
        if selected < 0:
            selected = 0
        if selected >= len(self.items):
            selected = len(self.items) - 1

        page_start = (selected // self.rows) * self.rows
        page = (selected // self.rows) + 1
        pages = (len(self.items) + self.rows - 1) // self.rows

        display.text("{}/{}".format(page, pages), self.x + offset_x + 102, 1, 0)

        for row in range(self.rows):
            idx = page_start + row
            if idx >= len(self.items):
                break

            row_y = self.y + offset_y + (row * self.row_h)
            label, target, cycle_key = self.items[idx]
            if cycle_key:
                prefix = "[x]" if state.get(cycle_key, True) else "[ ]"
            elif target == "timer":
                prefix = "[~]"
            else:
                prefix = "   "
            line = "{}{}".format(prefix, label)

            if idx == selected:
                display.fill_rect(self.x + offset_x, row_y, 128, self.row_h, 1)
                display.text(">", self.x + offset_x + 2, row_y + 1, 0)
                display.text(line, self.x + offset_x + 12, row_y + 1, 0)
            else:
                display.text(" ", self.x + offset_x + 2, row_y + 1, 1)
                display.text(line, self.x + offset_x + 12, row_y + 1, 1)


def create_menu_view():
    """Factory for the quick menu view."""
    root = Template([
        Rect(0, 0, 128, 10, fill=True),
        Text("QUICK MENU", 24, 1, color=0),
        MenuList(MENU_ITEMS, y=12),
        Rect(0, 54, 128, 10, fill=False),
        ScaledText("A:Move B:Open HoldB:Toggle A+B:Back", 2, 56, scale=0.75),
    ])
    return View("menu", root)
