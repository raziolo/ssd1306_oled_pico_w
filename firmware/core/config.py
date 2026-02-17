import json
import os

CONFIG_FILE = "config.json"

DEFAULT_CONFIG = {
    "time_format": "24h",
    "timezone_offset": 0,
    "brightness": 75,
    "wifi_sync_int": "15m",
    "auto_cycle": True,
    "cycle_interval_s": 30,
    "combo_long_press_ms": 1200,
    "cycle_digital_clock": True,
    "cycle_analog_clock": True,
    "cycle_dashboard": True,
    "cycle_message": True,
    "timer_set_h": 0,
    "timer_set_m": 5,
    "timer_set_s": 0,
}

def load_config():
    """Loads config from filesystem or returns defaults."""
    cfg = DEFAULT_CONFIG.copy()
    try:
        # Check if file exists by trying to open it
        with open(CONFIG_FILE, "r") as f:
            loaded = json.load(f)
            if isinstance(loaded, dict):
                cfg.update(loaded)
            else:
                print("[CONFIG] Invalid config format, using defaults.")
    except Exception:
        # File likely doesn't exist or is malformed
        print(f"[CONFIG] No config found, using defaults.")
    return cfg

def save_config(config_dict):
    """Saves config to filesystem."""
    try:
        with open(CONFIG_FILE, "w") as f:
            json.dump(config_dict, f)
        print("[CONFIG] Settings saved.")
    except Exception as e:
        print(f"[CONFIG] Save failed: {e}")
