import network
import time
import secrets

def connect():
    wlan = network.WLAN(network.STA_IF)
    wlan.active(True)
    
    if not wlan.isconnected():
        print(f"Connecting to WiFi: {secrets.WIFI_SSID}...")
        wlan.connect(secrets.WIFI_SSID, secrets.WIFI_PASSWORD)
        
        # Wait for connection with timeout
        max_wait = 10
        while max_wait > 0:
            if wlan.status() < 0 or wlan.status() >= 3:
                break
            max_wait -= 1
            print('Waiting for connection...')
            time.sleep(1)

    if wlan.isconnected():
        status = wlan.ifconfig()
        print(f"Connected! IP Address: {status[0]}")
        return True
    else:
        print(f"Failed to connect. Status: {wlan.status()}")
        return False
