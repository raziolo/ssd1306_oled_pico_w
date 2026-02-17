MENU_ITEMS = [
    ("DIGITAL CLK", "digital_clock", "cycle_digital_clock"),
    ("ANALOG CLK", "analog_clock", "cycle_analog_clock"),
    ("DASHBOARD", "dashboard", "cycle_dashboard"),
    ("MESSAGE", "message", "cycle_message"),
    ("TIMER", "timer", None),
    ("SETTINGS", "settings", None),
]

MENU_TARGETS = [item[1] for item in MENU_ITEMS]
