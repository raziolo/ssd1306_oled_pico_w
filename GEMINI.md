# Project Context: SSD1306 Messages

This document serves as a persistent memory and architectural guide for Gemini CLI.

## Key Features
- **Recursive Erase**: Uses a MicroPython script executed via `exec` to reliably clean the Pico filesystem (handles directories and avoids CLI parsing errors).
- **NTP Time Sync**: Integrated `ntptime` with automatic retries and configurable timezone offsets via `.env`.
- **UI Framework (`ui.py`)**:
  - `UIContext`: Global state management.
  - `Component` architecture: Extensible base class for UI elements.
  - `Text` templating: Logic to replace `{{key}}` with context values.
  - `UIManager`: Handles view transitions and render loops.
- **Hardware Stability**: Migrated to `SoftSPI` to resolve pin conflicts on GP16 (Hardware MISO) when used as a DC pin.

## Technical Stack
- **Language**: MicroPython (firmware), Python 3.12+ (tooling).
- **Tools**: `uv` for package management, `mpremote` for device communication.
- **Hardware**: Raspberry Pi Pico, SSD1306 OLED (128x64 SPI).
- **Libraries**: `framebuf` (MicroPython native).

## Workflows
- **Rescue Workflow**: When the Pico is stuck in a boot loop, the `rescue` command interrupts execution, erases the filesystem, and uploads a safe `main.py`.
- **View Switching**: The `UIManager` allows for smooth transitions between different `View` objects without manual screen clearing logic.

## TODOs
- [ ] Implement more primitives (Circle, Line graphs).
- [ ] Add support for multiple fonts.
- [ ] Implement a simple HTTP server or MQTT client for remote message updates.
- [ ] Add battery voltage monitoring to the Dashboard view.
- [ ] Optimize `ui.update()` to only redraw dirty components.
