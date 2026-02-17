# UI Framework Documentation (`ui/`)

The UI framework is a lightweight, component-based system designed for the SSD1306 OLED display. It has been modularized for better maintainability.

## Directory Structure
- `ui/base.py`: Core components (`Text`, `Rect`, `Icon`, etc.) and `UIContext`.
- `ui/manager.py`: `UIManager` for handling views and rendering.
- `ui/views/`: Directory containing factory functions for specific screens (`dashboard`, `digital_clock`, `analog_clock`, `message`, `timer`, `timer_running`, `timer_done`, `message_history`, `settings`, `menu`).

## Core Concepts

### 1. UIContext (`ui/base.py`)
Holds the global state. Components bind to keys in this state for dynamic updates.

### 2. Components (`ui/base.py`)
- `Text`: Supports `{{ key }}` templating.
- `Rect`: Basic shapes.
- `Icon`: Bitmap rendering.
- `ProgressBar`: Automatic progress visualization.
- `Template`: Composite container.
- `Text` and `ScaledText` support per-instance `scroll_speed` for faster/slower scrolling.

### 3. Views (`ui/views/`)
Views are defined in separate files (e.g., `dashboard.py`, `timer.py`) to keep the UI logic organized.

### 4. UIManager (`ui/manager.py`)
Orchestrates view transitions.
- Rendering now runs on either `dirty` state changes or active animation/scroll flags for smoother motion.

### 5. Input + Navigation Patterns
- Global shortcut: fast double-click on `BTN_B` opens the `menu` view from any screen.
- Global long-press combo `A+B` opens the `menu` view from any non-blocking screen.
- After long-press open, combo handling is gated until buttons are released to prevent accidental immediate menu close.
- In `menu` view:
  - `BTN_A` moves selection.
  - `BTN_B` opens selected view.
  - `BTN_B` long-press toggles cycle checkbox for supported entries.
  - `A+B` short combo returns to previous view.
- When a view is opened from `menu`, `auto_cycle` is set to `False` and persisted to config.
- Cycle checkboxes are available for default-cycle views (`digital_clock`, `analog_clock`, `dashboard`, `message`).
- `settings` is excluded from cycle toggles and is opened only from menu.
- `settings` includes an explicit `Exit Settings` row selectable with `BTN_B`.
- `timer_running` cycle behavior is fixed and automatic while timer is active.
- `message` view `BTN_B` click opens `message_history` list view.

### 6. Timer View Enhancements
- Timer preset is rendered as boxed `HH:MM:SS` fields with active-field highlight.
- Mode/status line indicates current edit target and run state.
- Inline hints are shown in the footer:
  - Idle: `A:Field B:+/++ HoldB:0`
  - Running: `HoldA:Stop A+B:Home`
- Timer preset values (`timer_set_h`, `timer_set_m`, `timer_set_s`) are persisted in `config.json`.
- Active countdown uses dedicated `timer_running` view with a large time readout and stop-focused controls.
- `timer_running` is included in default auto/manual view cycling only while the timer is actively running.
- On completion, a blocking `timer_done` alert view is shown with an animated icon.
- `timer_done` must be dismissed manually with `BTN_B` click before normal navigation resumes.
- Main loop runs at higher frequency (`~100Hz`) for faster input and smoother UI updates.
- Dashboard no longer renders message content; message text/timestamp are shown in the dedicated `message` view.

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
