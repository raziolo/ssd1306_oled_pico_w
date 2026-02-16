import machine
from drivers import ssd1306
import secrets
import time

class DisplayManager:
    def __init__(self):
        self.width = secrets.WIDTH
        self.height = secrets.HEIGHT
        self.display = None
        self.init_success = False
        
        try:
            print("Initializing Display...")
            # Pins from secrets
            dc = machine.Pin(secrets.PIN_DC, machine.Pin.OUT)
            res = machine.Pin(secrets.PIN_RST, machine.Pin.OUT)
            cs = machine.Pin(secrets.PIN_CS, machine.Pin.OUT)
            sck = machine.Pin(secrets.PIN_CLK)
            mosi = machine.Pin(secrets.PIN_DIN)
            
            # Manual Reset Toggling
            # Many SSD1306 drivers don't do this automatically
            res.low()
            time.sleep_ms(100)
            res.high()
            time.sleep_ms(100)
            
            # Using SoftSPI to avoid hardware SPI pin conflicts (especially GP16/MISO)
            # SSD1306 usually expects Mode 0 (polarity=0, phase=0)
            self.spi = machine.SoftSPI(
                baudrate=10000000, 
                polarity=0, 
                phase=0, 
                sck=sck, 
                mosi=mosi, 
                miso=machine.Pin(15) # dummy miso if needed, but SoftSPI usually doesn't care
            )
            
            self.display = ssd1306.SSD1306_SPI(
                self.width, 
                self.height, 
                self.spi, 
                dc=dc, 
                res=res, 
                cs=cs
            )
            self.init_success = True
            print("Display Initialized Successfully")
            self.clear()
            
        except Exception as e:
            print(f"Display Initialization Failed: {e}")
            self.init_success = False

    def clear(self):
        if not self.init_success: return
        self.display.fill(0)
        self.display.show()

    def show_text(self, lines, x_offset=0, y_offset=0):
        if not self.init_success: return
        self.display.fill(0)
        y = y_offset
        for line in lines:
            self.display.text(line, x_offset, y, 1)
            y += 10 # standard font height is 8, adding padding
        self.display.show()

    def show_status(self, title, status_lines):
        if not self.init_success: return
        self.display.fill(0)
        self.display.text(title, 0, 0, 1)
        self.display.hline(0, 9, self.width, 1)
        
        y = 12
        for line in status_lines:
            self.display.text(line, 0, y, 1)
            y += 10
        self.display.show()

    def test_pattern(self):
        if not self.init_success: return
        self.display.fill(0)
        self.display.rect(0, 0, self.width, self.height, 1)
        self.display.line(0, 0, self.width, self.height, 1)
        self.display.line(0, self.height, self.width, 0, 1)
        self.display.text("TEST", self.width//2 - 16, self.height//2 - 4, 1)
        self.display.show()

    def set_brightness(self, level):
        """Sets display contrast (0-100)."""
        if not self.init_success: return
        # SSD1306 contrast is 0-255
        contrast = int((level / 100) * 255)
        self.display.contrast(contrast)

# Global instance for easy import
display = DisplayManager()
