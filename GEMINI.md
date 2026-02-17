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
- **Quick Menu**: Global `BTN_B` double-click opens a paged menu view for direct navigation (Digital Clock, Analog Clock, Dashboard, Message, Timer, Settings).
- **Menu-to-View Safety Rule**: Opening any view from the menu forces `auto_cycle = False` and persists the setting.
- **Combo Hold Guard**: After opening `menu` via long `A+B`, combo handling now waits for full button release to avoid accidental immediate auto-close.
- **Timer UX Upgrade**: Timer view now has clearer HH:MM:SS edit boxes, mode/status text, and in-view input hints.
- **Timer Preset Persistence**: `timer_set_h`, `timer_set_m`, and `timer_set_s` are now config-backed and survive reboot/session restarts.
- **Temporary Timer Rotation**: `timer_running` joins the default view cycle only when `timer_active=True`.
- **Dedicated Active Timer Screen**: `timer_running` view is shown while countdown is active with a large time readout and stop-focused hints.
- **Blocking Timer Completion Alert**: `timer_done` view appears at countdown completion with an animated bell and requires manual dismiss.
- **Cycle Presets in Menu**: Menu supports persisted checkboxes for default rotation of `digital_clock`, `analog_clock`, `dashboard`, and `message`.
- **UI Responsiveness Tuning**: Faster main loop/input polling, reduced click/double-click latency, and animation-aware rendering for smoother scrolling.
- **Configurable Combo Long Press**: Global `A+B` long-press threshold is now `combo_long_press_ms` in `config.json` (default `1200` ms).
- **Message Sync + History**: Firmware periodically fetches current message/history from FastAPI (`/api/v1/message`, `/api/v1/history`) using token auth, with retry backoff and request timeouts.
- **Token Auth Compatibility**: API token validation now accepts plaintext tokens (SHA-256 checked against digest) and already-digested tokens for backward compatibility.
- **Message Source of Truth**: Backend now resolves current message from the latest history row, guaranteeing clients always read the newest posted message.
- **History Override Toggle**: Selecting a message from on-device history sets a local override; long-press `BTN_B` on message view returns immediately to live/latest message sync behavior.
- **Message View Readability Upgrade**: Long message body now scrolls vertically inside a bounded box (word-wrapped, no horizontal overflow). Holding `BTN_A` during scroll temporarily increases speed for faster reading.
- **Configurable Cycle Interval**: Settings now include `Cycle Time` with presets (`30s`, `1m`, `2m`, `3m`, `5m`, `10m`, `30m`, `60m`), persisted as `cycle_interval_s`. It is editable only when `auto_cycle=True`.
- **Dashboard Message Policy**: Dashboard no longer renders message/timestamp; message content lives in a dedicated `message` view.
- **Cron Stability Guard**: Cron jobs now avoid overlapping runs, preventing repeated network task pile-ups.
- **History Browser View**: `message_history` view allows on-device list navigation and selection of historical messages for dashboard display.
- **Pico Manager Port Resilience**: `utils/pico_manager.py` now resolves COM ports dynamically per command/reconnect and retries on transient serial access errors.
- **Hardware Stability**: Migrated to `SoftSPI` to resolve pin conflicts on GP16 (Hardware MISO) when used as a DC pin.

## Technical Stack
- **Language**: MicroPython (firmware), Python 3.12+ (tooling).
- **Tools**: `uv` for package management, `mpremote` for device communication.
- **Hardware**: Raspberry Pi Pico, SSD1306 OLED (128x64 SPI).
- **Libraries**: `framebuf` (MicroPython native).

## Workflows
- **Rescue Workflow**: When the Pico is stuck in a boot loop, the `rescue` command interrupts execution, erases the filesystem, and uploads a safe `main.py`.
- **View Switching**: The `UIManager` allows for smooth transitions between different `View` objects without manual screen clearing logic.
- **Menu Navigation Workflow**:
  - Double-click `BTN_B` quickly to open `menu`.
  - Global long-press `A+B` opens `menu` from non-blocking views.
  - Use `BTN_A` to move selection.
  - Use `BTN_B` to open selected view (disables/persists `auto_cycle=False`).
  - Use long-press `BTN_B` on checkbox-enabled rows to toggle participation in default cycle.
  - Use short `A+B` combo to go back to the previously active view.
  - `settings` is reachable only through `menu`.
- **Settings Workflow**:
  - Added a dedicated `Exit Settings` row selectable with `BTN_A` and confirmable with `BTN_B`.
- **Timer Interaction Workflow**:
  - `BTN_A` click cycles selected field (`H -> M -> S -> None`).
  - `BTN_B` click increments selected value, hold accelerates increments (`repeat`).
  - `BTN_B` long-press on selected field resets that field to `0`.
  - `BTN_A` long-press starts/stops the countdown.
  - While running, `timer_running` is included in normal auto/manual view rotation; when stopped, it is removed from that cycle.
  - Only one timer instance is allowed; start triggers are ignored while already active.
  - In `timer_running`, short `A+B` performs cycle trigger like other cycle views.
  - At `00:00:00`, UI switches to blocking `timer_done`; dismiss via `BTN_B` click.
  - `timer_running` bottom hint uses faster scrolling settings for more readable long hints.
- **Message Workflow**:
  - API base URL/prefix/token are provided from env and injected into firmware `secrets.py`.
  - Cron job syncs message data and updates dedicated message view + history cache.
  - `message` view shows full message text and scrolling timestamp/hints.
  - In `message` view, `BTN_B` opens message history; `BTN_A` navigates, `BTN_B` picks entry for display.
- **Pico Access Troubleshooting**:
  - If sync/monitor intermittently fails, check for stale fixed COM port assignments and other open serial clients.
  - New manager logic retries and falls back to detected Pico port when configured port disappears after reboot/reset.

## TODOs
- [ ] Implement more primitives (Circle, Line graphs).
- [ ] Add support for multiple fonts.
- [ ] Implement a simple HTTP server or MQTT client for remote message updates.
- [ ] Add battery voltage monitoring to the Dashboard view.
- [ ] Optimize `ui.update()` to only redraw dirty components.
