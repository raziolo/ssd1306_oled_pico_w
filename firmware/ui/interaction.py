import time
from ui.menu_config import MENU_ITEMS, MENU_TARGETS


CYCLE_INTERVAL_OPTIONS = (30, 60, 120, 180, 300, 600, 1800, 3600)


def _fmt_cycle_interval(seconds):
    if seconds < 60:
        return "{}s".format(seconds)
    mins = seconds // 60
    return "{}m".format(mins)


def _enabled_cycle_count(context):
    count = 0
    for _, _, cycle_key in MENU_ITEMS:
        if cycle_key and context.get(cycle_key, True):
            count += 1
    return count

class Interaction:
    """Base class for view-specific interactions."""
    def __init__(self, ui_manager):
        self.ui = ui_manager
        self.context = ui_manager.context

    def handle_event(self, button_name, event_type):
        """Override this to handle specific button events."""
        pass

    def handle_combo(self, buttons_pressed):
        """Handle short combination (e.g. A+B click)."""
        pass

class DashboardInteraction(Interaction):
    def handle_event(self, button_name, event_type):
        pass

    def handle_combo(self, buttons_pressed):
        if "BTN_A" in buttons_pressed and "BTN_B" in buttons_pressed:
            # Short A+B: Cycle View
            self.context.set("view_trigger_cycle", True)


class MessageInteraction(Interaction):
    def handle_event(self, button_name, event_type):
        if button_name == "BTN_B" and event_type == "click":
            self.ui.set_view("message_history")
        if button_name == "BTN_B" and event_type == "long_press":
            # Exit history override and return to live/latest payload immediately.
            self.context.set("message_history_override", False)
            self.context.set("message_text", self.context.get("message_live_text", ""))
            self.context.set(
                "message_timestamp_text",
                self.context.get("message_live_timestamp_text", "Never updated"),
            )
            self.context.set("message_status", "OK")
        if button_name == "BTN_A" and (event_type == "long_press" or event_type == "repeat"):
            self.context.set("message_scroll_boost_until", time.ticks_ms() + 220)

    def handle_combo(self, buttons_pressed):
        if "BTN_A" in buttons_pressed and "BTN_B" in buttons_pressed:
            self.context.set("view_trigger_cycle", True)

class SettingsInteraction(Interaction):
    def handle_event(self, button_name, event_type):
        idx = self.context.get("settings_index", 0)

        if button_name == "BTN_A":
            if event_type == "click":
                # Navigate Down (Format, Zone, Brightness, AutoCycle, CycleTime, Exit)
                self.context.set("settings_index", (idx + 1) % 6)

        if button_name == "BTN_B":
            if event_type == "click" or event_type == "repeat":
                if idx == 0: # Time Format
                    current = self.context.get("time_format", "24h")
                    self.context.set("time_format", "12h" if current == "24h" else "24h", save=True)
                
                elif idx == 1: # Time Zone
                    val = self.context.get("timezone_offset", 0)
                    new_val = val + 1
                    if new_val > 14: new_val = -12
                    self.context.set("timezone_offset", new_val, save=True)

                elif idx == 2: # Brightness
                    val = self.context.get("brightness", 50)
                    step = 5 if event_type == "repeat" else 1
                    new_val = (val + step)
                    if new_val > 100: new_val = 0
                    self.context.set("brightness", new_val, save=True)
                    # Apply immediately
                    from core.display import display
                    display.set_brightness(new_val)
                
                elif idx == 3: # Auto Cycle
                    current = self.context.get("auto_cycle", True)
                    self.context.set("auto_cycle", not current, save=True)
                elif idx == 4 and self.context.get("auto_cycle", True): # Cycle Time
                    current = int(self.context.get("cycle_interval_s", 30))
                    try:
                        pos = CYCLE_INTERVAL_OPTIONS.index(current)
                    except ValueError:
                        pos = 0
                    new_val = CYCLE_INTERVAL_OPTIONS[(pos + 1) % len(CYCLE_INTERVAL_OPTIONS)]
                    self.context.set("cycle_interval_s", new_val, save=True)
                    self.context.set("cycle_interval_display", _fmt_cycle_interval(new_val))
                elif idx == 5 and event_type == "click":  # Exit Settings
                    self.ui.set_view("menu")

    def handle_combo(self, buttons_pressed):
        if "BTN_A" in buttons_pressed and "BTN_B" in buttons_pressed:
            # Short A+B: Exit to Dashboard
            self.ui.set_view("dashboard")

class ClockInteraction(Interaction):
    """Interaction handler for clock views (just handles cycling)."""
    def handle_combo(self, buttons_pressed):
        if "BTN_A" in buttons_pressed and "BTN_B" in buttons_pressed:
            self.context.set("view_trigger_cycle", True)

class MenuInteraction(Interaction):
    def handle_event(self, button_name, event_type):
        idx = self.context.get("menu_index", 0)

        if button_name == "BTN_A" and (event_type == "click" or event_type == "repeat"):
            self.context.set("menu_index", (idx + 1) % len(MENU_TARGETS))

        if button_name == "BTN_B" and event_type == "click":
            target = MENU_ITEMS[idx][1]
            self.context.set("auto_cycle", False, save=True)
            self.ui.set_view(target)

        if button_name == "BTN_B" and event_type == "long_press":
            cycle_key = MENU_ITEMS[idx][2]
            if cycle_key:
                current = self.context.get(cycle_key, True)
                # Keep at least one default-cycle view enabled.
                if current and _enabled_cycle_count(self.context) <= 1:
                    return
                self.context.set(cycle_key, not current, save=True)

    def handle_combo(self, buttons_pressed):
        if "BTN_A" in buttons_pressed and "BTN_B" in buttons_pressed:
            self.ui.set_view(self.context.get("menu_last_view", "dashboard"))

class TimerInteraction(Interaction):
    def handle_event(self, button_name, event_type):
        field = self.context.get("timer_edit_field", 0)
        
        if button_name == "BTN_A":
            if event_type == "click":
                # Cycle through H -> M -> S -> None
                self.context.set("timer_edit_field", (field + 1) % 4)
            elif event_type == "long_press":
                # Start/Stop Timer
                active = self.context.get("timer_active", False)
                if not active:
                    # Trigger a restart of the timer in main.py
                    self.context.set("timer_trigger_start", True)
                else:
                    self.context.set("timer_active", False)
                    self.ui.set_view("timer")

        if button_name == "BTN_B" and field > 0:
            if event_type == "click" or event_type == "repeat":
                keys = [None, "timer_set_h", "timer_set_m", "timer_set_s"]
                max_vals = [0, 24, 60, 60]
                key = keys[field]
                val = self.context.get(key, 0)
                step = 5 if event_type == "repeat" else 1
                self.context.set(key, (val + step) % max_vals[field], save=True)

        # Quick reset while editing: hold B on a selected field.
        if button_name == "BTN_B" and event_type == "long_press" and field > 0:
            keys = [None, "timer_set_h", "timer_set_m", "timer_set_s"]
            key = keys[field]
            self.context.set(key, 0, save=True)

    def handle_combo(self, buttons_pressed):
        if "BTN_A" in buttons_pressed and "BTN_B" in buttons_pressed:
            self.ui.set_view("dashboard")

class TimerRunningInteraction(Interaction):
    """Interaction handler focused on stopping/exiting active timer."""
    def handle_event(self, button_name, event_type):
        if button_name == "BTN_A" and event_type == "long_press":
            self.context.set("timer_active", False)
            self.ui.set_view("timer")

    def handle_combo(self, buttons_pressed):
        if "BTN_A" in buttons_pressed and "BTN_B" in buttons_pressed:
            self.context.set("view_trigger_cycle", True)

class TimerDoneInteraction(Interaction):
    """Blocking timer-finished alert; user must dismiss manually."""
    def handle_event(self, button_name, event_type):
        if button_name == "BTN_B" and event_type == "click":
            self.context.set("timer_alert_active", False)
            self.ui.set_view("timer")

    def handle_combo(self, buttons_pressed):
        # Intentionally ignored: alert view is blocking until dismissed.
        pass


class MessageHistoryInteraction(Interaction):
    def _clip(self, text, n=14):
        txt = str(text) if text is not None else ""
        if len(txt) <= n:
            return txt
        return txt[: max(0, n - 3)] + "..."

    def handle_event(self, button_name, event_type):
        items = self.context.get("history_items", [])
        if not items:
            return

        idx = self.context.get("history_index", 0)
        if button_name == "BTN_A" and (event_type == "click" or event_type == "repeat"):
            self.context.set("history_index", (idx + 1) % len(items))

        if button_name == "BTN_B" and event_type == "click":
            chosen = items[idx]
            self.context.set("message_history_override", True)
            self.context.set("message_text", chosen.get("message", ""))
            self.context.set("message_text_short", self._clip(chosen.get("message", ""), 14))
            self.context.set(
                "message_timestamp_text",
                "Updated {} ({})".format(chosen.get("human", "unknown"), chosen.get("timestamp", "")),
            )
            self.context.set("message_status", "From history")
            self.ui.set_view("message")

    def handle_combo(self, buttons_pressed):
        if "BTN_A" in buttons_pressed and "BTN_B" in buttons_pressed:
            self.ui.set_view("message")

class InteractionManager:
    """Maps views to their interaction handlers and manages robust input states."""
    STATE_IDLE = 0
    STATE_CHECKING = 1
    STATE_HOLDING = 2
    STATE_COOLDOWN = 3

    def __init__(self, ui_manager):
        self.ui = ui_manager
        self.handlers = {}
        
        # State Machine
        self.state = self.STATE_IDLE
        self.state_time = 0
        self.combo_debounce_ms = 80   # Time both must be held
        self.long_press_ms = 1200     # Time to trigger global action (configurable)
        self.cooldown_ms = 250        # Time after release before new input
        
        self.combo_buttons = []
        self.long_action_fired = False
        self._needs_release = False

    def register(self, view_name, handler_class):
        self.handlers[view_name] = handler_class(self.ui)

    def _open_menu(self, now):
        current = self.ui.context.get("view", "dashboard")
        if current == "menu":
            return
        if current == "timer_done":
            return

        if current == "timer_running":
            current = "timer"

        try:
            idx = MENU_TARGETS.index(current)
        except ValueError:
            idx = 0

        self.ui.context.set("menu_last_view", current)
        self.ui.context.set("menu_index", idx)
        self.ui.set_view("menu")
        # Prevent held combo from being reinterpreted as an immediate "A+B back" in menu.
        self._needs_release = True
        self.state = self.STATE_COOLDOWN
        self.state_time = now

    def update(self, input_manager):
        now = time.ticks_ms()
        # Runtime-configurable combo long-press threshold.
        val = self.ui.context.get("combo_long_press_ms", 1200)
        try:
            self.long_press_ms = max(500, min(3000, int(val)))
        except Exception:
            self.long_press_ms = 1200
        
        # 1. Get current pressed state
        pressed = [name for name, btn in input_manager.buttons.items() if btn.is_pressed()]
        count_pressed = len(pressed)

        # 2. Get discrete events (clears the queue)
        events = input_manager.get_events()

        # Global shortcut: B double-click opens the menu from any view.
        for btn_name, ev_type in events:
            if btn_name == "BTN_B" and ev_type == "double_click":
                self._open_menu(now)
                events = []
                break

        # State Machine Logic
        if self.state == self.STATE_IDLE:
            if count_pressed > 1:
                # Potential combo start
                self.state = self.STATE_CHECKING
                self.state_time = now
                # Suppress events this frame if we suspect a combo
                events = [] 
            else:
                # Normal operation: Process events
                pass

        elif self.state == self.STATE_CHECKING:
            if count_pressed > 1:
                if time.ticks_diff(now, self.state_time) > self.combo_debounce_ms:
                    # Confirmed Combo Start
                    self.state = self.STATE_HOLDING
                    self.state_time = now
                    self.combo_buttons = list(pressed)
                    self.long_action_fired = False
            else:
                # Combo failed (buttons released too early)
                self.state = self.STATE_IDLE
            
            # Swallow all events during checking
            events = []

        elif self.state == self.STATE_HOLDING:
            # Update combo buttons list if it grows (e.g. pressed A then B, now both)
            if len(pressed) > len(self.combo_buttons):
                self.combo_buttons = list(pressed)

            duration = time.ticks_diff(now, self.state_time)
            
            # Check for Global Long Press Trigger while holding
            if not self.long_action_fired and duration > self.long_press_ms:
                if "BTN_A" in self.combo_buttons and "BTN_B" in self.combo_buttons:
                    if self.ui.context.get("view") == "timer_done":
                        self.long_action_fired = True
                    else:
                        print("[INTERACT] Global Long Press: Menu")
                        self._open_menu(now)
                
                self.long_action_fired = True
            
            # Check for Release
            if count_pressed == 0:
                if not self.long_action_fired:
                    # Released before long press -> Short Combo
                    # Execute view-specific logic
                    view_name = self.ui.context.get("view")
                    handler = self.handlers.get(view_name)
                    if handler:
                        print(f"[INTERACT] Short Combo: {self.combo_buttons}")
                        handler.handle_combo(self.combo_buttons)
                
                # All released, go to cooldown
                self.state = self.STATE_COOLDOWN
                self.state_time = now
            
            # Swallow all events while waiting for release
            events = []

        elif self.state == self.STATE_COOLDOWN:
            if count_pressed > 0 and self._needs_release:
                # Stay in cooldown until the user releases the buttons.
                self.state_time = now
            elif count_pressed == 0:
                self._needs_release = False
                if time.ticks_diff(now, self.state_time) > self.cooldown_ms:
                    self.state = self.STATE_IDLE
            
            # Swallow events during cooldown
            events = []

        # 3. Process Events (if not swallowed)
        if events:
            view_name = self.ui.context.get("view")
            handler = self.handlers.get(view_name)
            if handler:
                for btn_name, ev_type in events:
                    # print(f"[INTERACT] View: {view_name} | {btn_name}: {ev_type}")
                    handler.handle_event(btn_name, ev_type)
