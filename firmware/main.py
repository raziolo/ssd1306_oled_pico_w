import uasyncio as asyncio
import time
import machine

# Core Modules
from core import wifi as wifi_manager
from core import time as time_manager
from core import cron as cron_manager
from core.display import display
from jobs.system_stats import report_stats
from jobs.message_sync import sync_messages

# UI Modules
from ui.manager import UIManager
from ui.views.dashboard import create_dashboard_view
from ui.views.timer import create_timer_view
from ui.views.analog_clock import create_analog_clock_view
from ui.views.digital_clock import create_digital_clock_view
from ui.views.settings import create_settings_view
from ui.views.menu import create_menu_view
from ui.views.timer_running import create_timer_running_view
from ui.views.timer_done import create_timer_done_view
from ui.views.message_history import create_message_history_view
from ui.views.message import create_message_view
from ui.interaction import InteractionManager, DashboardInteraction, MessageInteraction, TimerInteraction, TimerRunningInteraction, TimerDoneInteraction, MessageHistoryInteraction, SettingsInteraction, ClockInteraction, MenuInteraction

# Input
from core.input import InputManager
import secrets


def _fmt_cycle_interval(seconds):
    if seconds < 60:
        return "{}s".format(seconds)
    return "{}m".format(seconds // 60)


async def main_loop():
    print("--- Pico Starting (Async) ---")

    # Initialize Input
    input_mgr = InputManager()
    btn_a = input_mgr.add_button(secrets.PIN_BTN_A, "BTN_A")
    btn_b = input_mgr.add_button(secrets.PIN_BTN_B, "BTN_B")

    # Initialize UI Manager
    ui = UIManager(display.display)
    ui.add_view(create_dashboard_view())
    ui.add_view(create_timer_view())
    ui.add_view(create_analog_clock_view())
    ui.add_view(create_digital_clock_view())
    ui.add_view(create_settings_view())
    ui.add_view(create_menu_view())
    ui.add_view(create_timer_running_view())
    ui.add_view(create_timer_done_view())
    ui.add_view(create_message_view())
    ui.add_view(create_message_history_view())
    ui.set_view("digital_clock")

    # Interaction Manager
    interact_mgr = InteractionManager(ui)
    interact_mgr.register("dashboard", DashboardInteraction)
    interact_mgr.register("message", MessageInteraction)
    interact_mgr.register("timer", TimerInteraction)
    interact_mgr.register("timer_running", TimerRunningInteraction)
    interact_mgr.register("timer_done", TimerDoneInteraction)
    interact_mgr.register("message_history", MessageHistoryInteraction)
    interact_mgr.register("settings", SettingsInteraction)
    interact_mgr.register("digital_clock", ClockInteraction)
    interact_mgr.register("analog_clock", ClockInteraction)
    interact_mgr.register("menu", MenuInteraction)

    # Initial Boot Screen
    display.show_status("BOOTING", ["Initializing UI...", "WiFi Setup..."])
    
    # Apply initial brightness
    display.set_brightness(ui.context.get("brightness"))

    # Try to connect to WiFi
    if wifi_manager.connect():
        print("WiFi Setup Successful")
        ui.context.set("wifi_status", "Connected")
        if time_manager.sync_time():
            ui.context.set("wifi_status", "Connected (Synced)")
    else:
        print("WiFi Setup Failed")
        ui.context.set("wifi_status", "Failed")

    # Setup Cron Jobs
    cron_manager.manager.add_job("SystemStats", 30, report_stats, args=(ui.context,))
    cron_manager.manager.add_job("MessageSync", 20, sync_messages, args=(ui.context,))
    cron_manager.manager.start()

    # Timer Setup (from persisted preset)
    timer_duration = (
        ui.context.get("timer_set_h") * 3600
        + ui.context.get("timer_set_m") * 60
        + ui.context.get("timer_set_s")
    )
    timer_start_abs = time.time()
    ui.context.set("timer_active", False)

    # Variables for loop
    last_view_switch = time.time()

    while True:
        now = time.time()
        view_cycle = []
        if ui.context.get("cycle_digital_clock", True):
            view_cycle.append("digital_clock")
        if ui.context.get("cycle_analog_clock", True):
            view_cycle.append("analog_clock")
        if ui.context.get("cycle_dashboard", True):
            view_cycle.append("dashboard")
        if ui.context.get("cycle_message", True):
            view_cycle.append("message")
        if not view_cycle:
            view_cycle = ["dashboard"]
        if ui.context.get("timer_active"):
            view_cycle.append("timer_running")
        
        # 0. Handle Manual Cycle (A+B)
        if ui.context.get("view_trigger_cycle"):
            current_view = ui.context.get("view")
            try:
                idx = view_cycle.index(current_view)
                next_view = view_cycle[(idx + 1) % len(view_cycle)]
            except ValueError:
                next_view = view_cycle[0]
            ui.set_view(next_view)
            ui.context.set("view_trigger_cycle", False)
            last_view_switch = now

        # 1. Update Clock State
        offset = ui.context.get("timezone_offset")
        h, m, s = time_manager.get_local_time(offset=offset)
        fmt_24 = (ui.context.get("time_format") == "24h")
        ui.context.set("time", time_manager.get_formatted_time(format_24h=fmt_24, offset=offset))
        ui.context.set("date", time_manager.get_formatted_date(offset=offset))
        ui.context.set("hours", h % 12 + m/60) # Smooth hour hand
        ui.context.set("minutes", m)
        ui.context.set("seconds", s)
        if ui.context.get("auto_cycle", True):
            ui.context.set(
                "cycle_interval_display",
                _fmt_cycle_interval(int(ui.context.get("cycle_interval_s", 30))),
            )
        else:
            ui.context.set("cycle_interval_display", "Auto OFF")

        # Keep message retry status live while backoff is active.
        next_try = ui.context.get("message_sync_next_try", 0)
        if next_try:
            remaining_retry = int(next_try - now)
            if remaining_retry > 0:
                ui.context.set("message_status", "Retry in {}s".format(remaining_retry))
        
        # 2. Update Timer State
        if ui.context.get("timer_trigger_start"):
            if not ui.context.get("timer_active"):
                timer_duration = (ui.context.get("timer_set_h") * 3600 + 
                                 ui.context.get("timer_set_m") * 60 + 
                                 ui.context.get("timer_set_s"))
                timer_start_abs = time.time()
                ui.context.set("timer_active", True)
                ui.set_view("timer_running")
            ui.context.set("timer_trigger_start", False)

        if ui.context.get("timer_active"):
            elapsed = now - timer_start_abs
            remaining = max(0, timer_duration - elapsed)
            
            rem_h = int(remaining // 3600)
            rem_m = int((remaining % 3600) // 60)
            rem_s = int(remaining % 60)
            ui.context.set("timer_label", "{:02d}:{:02d}:{:02d}".format(rem_h, rem_m, rem_s))
            ui.context.set("timer_progress", int((remaining / timer_duration) * 100) if timer_duration > 0 else 0)
            if remaining == 0:
                ui.context.set("timer_active", False)
                ui.context.set("timer_alert_active", True)
                ui.set_view("timer_done")
        else:
            ui.context.set("timer_label", "IDLE")
            ui.context.set("timer_progress", 0)
            if ui.context.get("view") == "timer_running" and not ui.context.get("timer_alert_active"):
                ui.set_view("timer")
        
        # 3. Periodically switch views (only for dashboard/clocks if auto_cycle enabled)
        if ui.context.get("auto_cycle") and ui.context.get("view") in view_cycle:
            cycle_interval_s = int(ui.context.get("cycle_interval_s", 30))
            if cycle_interval_s < 30:
                cycle_interval_s = 30
            if now - last_view_switch > cycle_interval_s:
                current_view = ui.context.get("view")
                idx = view_cycle.index(current_view)
                ui.set_view(view_cycle[(idx + 1) % len(view_cycle)])
                last_view_switch = now

        # 4. Handle Interaction
        interact_mgr.update(input_mgr)

        # Render UI on data changes or active animations.
        if ui.context.dirty or ui.context.animating:
            ui.update()
            ui.context.dirty = False
        
        # Faster loop for snappier inputs and smoother scrolling/animation.
        await asyncio.sleep_ms(10)

if __name__ == "__main__":
    try:
        asyncio.run(main_loop())
    except KeyboardInterrupt:
        print("Stopped by user")
