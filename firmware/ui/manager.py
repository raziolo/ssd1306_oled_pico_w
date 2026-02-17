from .base import UIContext

class UIManager:
    """Orchestrates views, state, and rendering."""
    def __init__(self, display):
        self.display = display
        self.context = UIContext()
        self.views = {}
        self.active_view = None

    def add_view(self, view):
        self.views[view.name] = view

    def set_view(self, name):
        if name in self.views:
            self.active_view = self.views[name]
            self.context.set("view", name)

    def update(self):
        if self.active_view:
            # Components can set this to keep refresh active for animation/scrolling.
            self.context.animating = False
            self.display.fill(0)
            self.active_view.render(self.display, self.context)
            self.display.show()
