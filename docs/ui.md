# UI Framework Documentation (`ui/`)

The UI framework is a lightweight, component-based system designed for the SSD1306 OLED display. It has been modularized for better maintainability.

## Directory Structure
- `ui/base.py`: Core components (`Text`, `Rect`, `Icon`, etc.) and `UIContext`.
- `ui/manager.py`: `UIManager` for handling views and rendering.
- `ui/views/`: Directory containing factory functions for specific screens (`dashboard`, `digital_clock`, `analog_clock`, `timer`, `settings`, `menu`).

## Core Concepts

### 1. UIContext (`ui/base.py`)
Holds the global state. Components bind to keys in this state for dynamic updates.

### 2. Components (`ui/base.py`)
- `Text`: Supports `{{ key }}` templating.
- `Rect`: Basic shapes.
- `Icon`: Bitmap rendering.
- `ProgressBar`: Automatic progress visualization.
- `Template`: Composite container.

### 3. Views (`ui/views/`)
Views are defined in separate files (e.g., `dashboard.py`, `timer.py`) to keep the UI logic organized.

### 4. UIManager (`ui/manager.py`)
Orchestrates view transitions.

### 5. Input + Navigation Patterns
- Global shortcut: fast double-click on `BTN_B` opens the `menu` view from any screen.
- In `menu` view:
  - `BTN_A` moves selection.
  - `BTN_B` opens selected view.
  - `A+B` short combo returns to previous view.
- When a view is opened from `menu`, `auto_cycle` is set to `False` and persisted to config.

## Example Usage

```python
from ui.manager import UIManager
from ui.views.dashboard import create_dashboard_view
from core.display import display

ui = UIManager(display.display)
ui.add_view(create_dashboard_view())
ui.set_view("dashboard")
ui.update()
```
