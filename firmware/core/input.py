import machine
import time
import uasyncio as asyncio

class Button:
    """Robust button handler with debouncing and event detection."""
    def __init__(self, pin_num, name, pull=machine.Pin.PULL_UP, active_low=True):
        self.pin = machine.Pin(pin_num, machine.Pin.IN, pull)
        self.name = name
        self.active_low = active_low
        self.state = False
        self.last_state = False
        self.press_time = 0
        self.release_time = 0
        
        # Event flags
        self.clicked = False
        self.double_clicked = False
        self.long_pressed = False
        self.repeat = False
        
        self._click_count = 0
        self._last_click_time = 0
        self._long_press_triggered = False
        self._last_repeat_time = 0

        # Timing profile tuned for responsiveness.
        self.debounce_ms = 40
        self.long_press_ms = 700
        self.double_click_ms = 180
        self.poll_ms = 10

    def is_pressed(self):
        val = self.pin.value()
        return not val if self.active_low else bool(val)

    async def _loop(self):
        # Startup delay to let pins settle
        await asyncio.sleep_ms(100)
        # print(f"[INPUT] Initializing {self.name} on pin {self.pin} (Value: {self.pin.value()})")
        
        while True:
            current_pressed = self.is_pressed()
            now = time.ticks_ms()

            if current_pressed and not self.last_state:
                # Press started
                # print(f"[INPUT] {self.name} Physical Press (Pin: {self.pin.value()})")
                self.press_time = now
                self._long_press_triggered = False
                self._last_repeat_time = now
            elif not current_pressed and self.last_state:
                # Release happened
                duration = time.ticks_diff(now, self.press_time)
                # print(f"[INPUT] {self.name} Physical Release (Duration: {duration}ms)")
                if duration > self.debounce_ms:
                    if not self._long_press_triggered:
                        self._click_count += 1
                        self._last_click_time = now
                self.release_time = now

            # Detect Long Press and Repeat
            if current_pressed:
                hold_duration = time.ticks_diff(now, self.press_time)
                
                if not self._long_press_triggered and hold_duration > self.long_press_ms:
                    self.long_pressed = True
                    self._long_press_triggered = True
                    self._click_count = 0
                    self._last_repeat_time = now
                
                # Acceleration Logic: Repeat fires faster the longer it is held
                if self._long_press_triggered:
                    # Starting at 250ms, ramping down to 100ms
                    repeat_interval = max(80, 220 - (hold_duration - self.long_press_ms) // 12)
                    if time.ticks_diff(now, self._last_repeat_time) > repeat_interval:
                        self.repeat = True
                        self._last_repeat_time = now

            # Detect Click vs Double Click (after a delay)
            if self._click_count > 0 and time.ticks_diff(now, self._last_click_time) > self.double_click_ms:
                if self._click_count == 1:
                    self.clicked = True
                elif self._click_count >= 2:
                    self.double_clicked = True
                self._click_count = 0

            self.last_state = current_pressed
            await asyncio.sleep_ms(self.poll_ms)

    def get_event(self):
        """Returns the first pending event and clears it."""
        if self.clicked:
            self.clicked = False
            return "click"
        if self.double_clicked:
            self.double_clicked = False
            return "double_click"
        if self.long_pressed:
            self.long_pressed = False
            return "long_press"
        if self.repeat:
            self.repeat = False
            return "repeat"
        return None

class InputManager:
    """Manages multiple buttons and detects combinations/macros."""
    def __init__(self):
        self.buttons = {}
        self.macros = [] # List of (combo_tuple, callback)

    def add_button(self, pin, name):
        btn = Button(pin, name)
        self.buttons[name] = btn
        asyncio.create_task(btn._loop())
        return btn

    def is_pressed(self, name):
        # print(name)
        return self.buttons[name].is_pressed() if name in self.buttons else False

    def get_events(self):
        """Collects events from all buttons."""
        events = []
        for name, btn in self.buttons.items():
            ev = btn.get_event()
            if ev:
                events.append((name, ev))
        
        # Check for simple combinations if buttons are held
        # E.g., Both buttons pressed simultaneously
        if len(self.buttons) >= 2:
            names = list(self.buttons.keys())
            if self.is_pressed(names[0]) and self.is_pressed(names[1]):
                # To avoid spamming, we might want to handle this differently
                # but for now, it's a raw check
                pass

        return events
