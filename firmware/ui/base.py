import framebuf
import math
import time

import core.config as config


CYCLE_INTERVAL_OPTIONS = (30, 60, 120, 180, 300, 600, 1800, 3600)


class UIContext:
    """Global state and data management for the UI."""
    def __init__(self):
        # Load persisted settings
        self.cfg = config.load_config()
        self.dirty = True # Needs initial redraw
        self.animating = False
        cycle_interval_s = self.cfg.get("cycle_interval_s", 30)
        if cycle_interval_s not in CYCLE_INTERVAL_OPTIONS:
            cycle_interval_s = 30
        
        self.state = {
            "title": "Pico Dashboard",
            "time": "00:00:00",
            "date": "2026-01-01",
            "wifi_status": "Disconnected",
            "battery": "100%",
            "view": "dashboard",
            "free_mem": "0KB",
            "system_status": "Starting",
            "message_status": "Waiting sync",
            "message_text": "No message yet",
            "message_text_short": "No message",
            "message_timestamp_text": "Never updated",
            "message_live_text": "No message yet",
            "message_live_timestamp_text": "Never updated",
            "message_history_override": False,
            "message_scroll_boost_until": 0,
            "history_items": [],
            "history_index": 0,
            "message_sync_busy": False,
            "message_sync_cycles": 0,
            "message_sync_failures": 0,
            "message_sync_next_try": 0,
            "timer_active": False,
            "timer_alert_active": False,
            "timer_remaining": 0,
            "timer_label": "00:00:00",
            "hours": 0,
            "minutes": 0,
            "seconds": 0,
            "time_format": self.cfg.get("time_format", "24h"),
            "timezone_offset": self.cfg.get("timezone_offset", 0),
            "brightness": self.cfg.get("brightness", 75),
            "auto_cycle": self.cfg.get("auto_cycle", True),
            "cycle_interval_s": cycle_interval_s,
            "cycle_interval_display": "",
            "combo_long_press_ms": self.cfg.get("combo_long_press_ms", 1200),
            "cycle_digital_clock": self.cfg.get("cycle_digital_clock", True),
            "cycle_analog_clock": self.cfg.get("cycle_analog_clock", True),
            "cycle_dashboard": self.cfg.get("cycle_dashboard", True),
            "cycle_message": self.cfg.get("cycle_message", True),
            "wifi_sync_int": self.cfg.get("wifi_sync_int", "15m"),
            "settings_index": 0,
            "menu_index": 0,
            "menu_last_view": "digital_clock",
            "timer_edit_field": 0, # 0: None, 1: H, 2: M, 3: S
            "timer_set_h": self.cfg.get("timer_set_h", 0),
            "timer_set_m": self.cfg.get("timer_set_m", 5),
            "timer_set_s": self.cfg.get("timer_set_s", 0)
        }
    
    def set(self, key, value, save=False):
        if self.state.get(key) != value:
            self.state[key] = value
            self.dirty = True
        
        if save and key in self.cfg:
            self.cfg[key] = value
            config.save_config(self.cfg)
    
    def get(self, key, default=None):
        return self.state.get(key, default)

class Component:
    """Base UI Component."""
    def __init__(self, x=0, y=0):
        self.x = x
        self.y = y

    def draw(self, display, offset_x=0, offset_y=0, state={}):
        pass

class Text(Component):
    """Text component with simple template support: {{key}} and auto-scrolling."""
    def __init__(self, text, x=0, y=0, w=128, color=1, scroll_speed=25):
        super().__init__(x, y)
        self.text_template = text
        self.w = w
        self.color = color
        self.scroll_pos = 0
        self.last_update = 0
        self.scroll_speed = scroll_speed

    def _resolve_template(self, state):
        text = self.text_template
        start = 0
        while True:
            start_idx = text.find("{{", start)
            if start_idx == -1: break
            end_idx = text.find("}}", start_idx)
            if end_idx == -1: break
            
            key = text[start_idx+2 : end_idx].strip()
            val = str(state.get(key, "??"))
            text = text[:start_idx] + val + text[end_idx+2:]
            start = start_idx + len(val)
        return text

    def draw(self, display, offset_x=0, offset_y=0, state={}):
        text = self._resolve_template(state)
        # 8 pixels per char for standard font
        text_width = len(text) * 8
        
        draw_x = self.x + offset_x
        draw_y = self.y + offset_y
        
        if text_width <= self.w:
            display.text(text, draw_x, draw_y, self.color)
        else:
            # Handle scrolling
            if hasattr(state, "animating"):
                state.animating = True
            now = time.ticks_ms()
            if time.ticks_diff(now, self.last_update) > self.scroll_speed: # Scroll speed
                self.scroll_pos = (self.scroll_pos + 1) % (text_width + 20)
                self.last_update = now
                if hasattr(state, "dirty"): state.dirty = True
            
            # Use a temporary buffer for clipping if needed, 
            # or just draw with offset (simplest for MicroPython)
            display.text(text, draw_x - self.scroll_pos, draw_y, self.color)
            # Repeat text for continuous scroll effect if it's far enough
            if self.scroll_pos > 20:
                display.text(text, draw_x + (text_width + 20) - self.scroll_pos, draw_y, self.color)

class ScaledText(Text):
    """Scaled text using the built-in 8x8 font with float scaling support."""
    def __init__(self, text, x=0, y=0, w=128, scale=1.0, color=1, scroll_speed=25):
        super().__init__(text, x, y, w, color, scroll_speed=scroll_speed)
        self.scale = scale
        self.char_buf = bytearray(8)
        self.char_fbuf = framebuf.FrameBuffer(self.char_buf, 8, 8, framebuf.MONO_HLSB)

    def draw(self, display, offset_x=0, offset_y=0, state={}):
        text = self._resolve_template(state)
        char_w = int(8 * self.scale)
        text_width = len(text) * char_w
        
        draw_x = self.x + offset_x
        draw_y = self.y + offset_y
        
        current_scroll = 0
        if text_width > self.w:
            if hasattr(state, "animating"):
                state.animating = True
            now = time.ticks_ms()
            if time.ticks_diff(now, self.last_update) > self.scroll_speed:
                self.scroll_pos = (self.scroll_pos + 1) % (text_width + 20)
                self.last_update = now
                if hasattr(state, "dirty"): state.dirty = True
            current_scroll = self.scroll_pos

        def _draw_string(tx, ty, s):
            cx = tx
            for char in s:
                if cx + char_w < 0 or cx > 128: # Basic horizontal clipping
                    cx += char_w
                    continue
                
                self.char_fbuf.fill(0)
                self.char_fbuf.text(char, 0, 0, 1)
                
                # Render scaled char
                s_int = max(1, int(self.scale))
                # For float scales < 1 or non-integers, we use the integer part for fill_rect
                # but step with the float value
                for row in range(8):
                    for col in range(8):
                        if self.char_fbuf.pixel(col, row):
                            display.fill_rect(
                                int(cx + col * self.scale),
                                int(ty + row * self.scale),
                                s_int, s_int, self.color
                            )
                cx += char_w

        _draw_string(draw_x - current_scroll, draw_y, text)
        if current_scroll > 20:
            _draw_string(draw_x + (text_width + 20) - current_scroll, draw_y, text)

class Line(Component):
    """Straight line component."""
    def __init__(self, x1, y1, x2, y2, color=1):
        super().__init__(x1, y1)
        self.x2 = x2
        self.y2 = y2
        self.color = color

    def draw(self, display, offset_x=0, offset_y=0, state={}):
        display.line(self.x + offset_x, self.y + offset_y, self.x2 + offset_x, self.y2 + offset_y, self.color)

class Circle(Component):
    """Circle component."""
    def __init__(self, x, y, r, fill=False, color=1):
        super().__init__(x, y)
        self.r = r
        self.fill = fill
        self.color = color

    def draw(self, display, offset_x=0, offset_y=0, state={}):
        cx = self.x + offset_x
        cy = self.y + offset_y
        r = self.r
        
        if self.fill:
            for i in range(-r, r + 1):
                h = int(math.sqrt(r*r - i*i))
                display.line(cx + i, cy - h, cx + i, cy + h, self.color)
        else:
            x = r
            y = 0
            err = 0
            while x >= y:
                display.pixel(cx + x, cy + y, self.color)
                display.pixel(cx + y, cy + x, self.color)
                display.pixel(cx - y, cy + x, self.color)
                display.pixel(cx - x, cy + y, self.color)
                display.pixel(cx - x, cy - y, self.color)
                display.pixel(cx - y, cy - x, self.color)
                display.pixel(cx + y, cy - x, self.color)
                display.pixel(cx + x, cy - y, self.color)
                y += 1
                err += 1 + 2*y
                if 2*(err-x) + 1 > 0:
                    x -= 1
                    err += 1 - 2*x

class Hand(Component):
    """Analog clock hand."""
    def __init__(self, cx, cy, length, key, max_val=60, color=1):
        super().__init__(cx, cy)
        self.length = length
        self.key = key
        self.max_val = max_val
        self.color = color

    def draw(self, display, offset_x=0, offset_y=0, state={}):
        val = state.get(self.key, 0)
        # Calculate angle (0 degrees is at the top/12 o'clock)
        angle = (val / self.max_val) * 2 * math.pi - math.pi / 2
        
        x2 = int(self.x + offset_x + math.cos(angle) * self.length)
        y2 = int(self.y + offset_y + math.sin(angle) * self.length)
        
        display.line(self.x + offset_x, self.y + offset_y, x2, y2, self.color)

class Rect(Component):
    """Primitive shape: Rectangle."""
    def __init__(self, x, y, w, h, fill=False, color=1):
        super().__init__(x, y)
        self.w = w
        self.h = h
        self.fill = fill
        self.color = color

    def draw(self, display, offset_x=0, offset_y=0, state={}):
        if self.fill:
            display.fill_rect(self.x + offset_x, self.y + offset_y, self.w, self.h, self.color)
        else:
            display.rect(self.x + offset_x, self.y + offset_y, self.w, self.h, self.color)

class Icon(Component):
    """Bitmap icon component."""
    def __init__(self, data, x, y, w, h, color=1):
        super().__init__(x, y)
        self.w = w
        self.h = h
        self.fbuf = framebuf.FrameBuffer(bytearray(data), w, h, framebuf.MONO_HLSB)
        self.color = color

    def draw(self, display, offset_x=0, offset_y=0, state={}):
        display.blit(self.fbuf, self.x + offset_x, self.y + offset_y, self.color)

class ProgressBar(Component):
    """Visual progress indicator."""
    def __init__(self, x, y, w, h, key, color=1):
        super().__init__(x, y)
        self.w = w
        self.h = h
        self.key = key
        self.color = color

    def draw(self, display, offset_x=0, offset_y=0, state={}):
        val = state.get(self.key, 0)
        # Assuming val is 0-100
        progress_w = int((val / 100) * (self.w - 4))
        display.rect(self.x + offset_x, self.y + offset_y, self.w, self.h, self.color)
        display.fill_rect(self.x + offset_x + 2, self.y + offset_y + 2, progress_w, self.h - 4, self.color)

class Template(Component):
    """Composite component: acts as a container for other components."""
    def __init__(self, children, x=0, y=0):
        super().__init__(x, y)
        self.children = children

    def draw(self, display, offset_x=0, offset_y=0, state={}):
        for child in self.children:
            child.draw(display, self.x + offset_x, self.y + offset_y, state)

class View:
    """A collection of components representing a screen."""
    def __init__(self, name, root_component):
        self.name = name
        self.root = root_component

    def render(self, display, state):
        self.root.draw(display, 0, 0, state)

# --- Built-in Icons (8x8) ---
ICONS = {
    "wifi": [0x3C, 0x42, 0x81, 0x3C, 0x42, 0x18, 0x00, 0x18],
    "clock": [0x3C, 0x42, 0x99, 0xA1, 0xA1, 0x99, 0x42, 0x3C],
    "bolt": [0x08, 0x1C, 0x3E, 0x1C, 0x38, 0x70, 0x20, 0x00],
    "calendar": [0xFF, 0x81, 0xBD, 0xBD, 0xBD, 0xBD, 0x81, 0xFF],
}
