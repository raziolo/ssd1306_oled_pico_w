# UI Framework Documentation (`ui/`)

The UI framework is a lightweight, component-based system designed for the SSD1306 OLED display. It has been modularized for better maintainability.

## Directory Structure
- `ui/base.py`: Core components (`Text`, `Rect`, `Icon`, etc.) and `UIContext`.
- `ui/manager.py`: `UIManager` for handling views and rendering.
- `ui/views/`: Directory containing factory functions for specific screens.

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
