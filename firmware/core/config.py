import json
import os

CONFIG_FILE = "config.json"

DEFAULT_CONFIG = {
    "time_format": "24h",
    "timezone_offset": 0,
    "brightness": 75,
    "wifi_sync_int": "15m",
    "auto_cycle": True
}

def load_config():
    """Loads config from filesystem or returns defaults."""
    try:
        # Check if file exists by trying to open it
        with open(CONFIG_FILE, "r") as f:
            return json.load(f)
    except Exception:
        # File likely doesn't exist or is malformed
        print(f"[CONFIG] No config found, using defaults.")
    return DEFAULT_CONFIG.copy()

def save_config(config_dict):
    """Saves config to filesystem."""
    try:
        with open(CONFIG_FILE, "w") as f:
            json.dump(config_dict, f)
        print("[CONFIG] Settings saved.")
    except Exception as e:
        print(f"[CONFIG] Save failed: {e}")
