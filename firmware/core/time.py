import ntptime
import time
import machine
import secrets

def sync_time():
    """Synchronize system time with NTP server."""
    print("Synchronizing time via NTP...")
    max_retries = 5
    for i in range(max_retries):
        try:
            # ntptime.settime() sets the internal RTC to UTC
            ntptime.settime()
            print("NTP Sync Successful (UTC)")
            return True
        except Exception as e:
            print(f"NTP Attempt {i+1} failed: {e}")
            time.sleep(2)
    return False

def get_local_time(offset=None):
    """Returns a tuple (HH, MM, SS) adjusted by the timezone offset."""
    if offset is None:
        import secrets
        offset = secrets.TIMEZONE_OFFSET
    
    local_seconds = time.time() + (offset * 3600)
    local_tm = time.localtime(local_seconds)
    return local_tm[3], local_tm[4], local_tm[5]

def get_formatted_time(format_24h=True, offset=None):
    """Returns time string in HH:MM:SS format or 12h AM/PM."""
    h, m, s = get_local_time(offset)
    if format_24h:
        return "{:02d}:{:02d}:{:02d}".format(h, m, s)
    else:
        suffix = "AM" if h < 12 else "PM"
        h_12 = h % 12
        if h_12 == 0: h_12 = 12
        return "{:02d}:{:02d} {}".format(h_12, m, suffix)

def get_formatted_date(offset=None):
    """Returns date string in YYYY-MM-DD format."""
    if offset is None:
        import secrets
        offset = secrets.TIMEZONE_OFFSET
        
    local_seconds = time.time() + (offset * 3600)
    tm = time.localtime(local_seconds)
    return "{:04d}-{:02d}-{:02d}".format(tm[0], tm[1], tm[2])
