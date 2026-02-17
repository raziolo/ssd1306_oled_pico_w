import os
import subprocess
import sys
import logging
import time
import serial
import serial.tools.list_ports
import msvcrt
from pathlib import Path
from dotenv import load_dotenv

# Configure logging
LOG_DIR = Path("logs")
LOG_DIR.mkdir(exist_ok=True)
log_file = LOG_DIR / "pico_manager.log"

logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(log_file),
        logging.StreamHandler(sys.stdout)
    ]
)

logger = logging.getLogger(__name__)

load_dotenv()

WIFI_SSID = os.getenv("WIFI_SSID")
WIFI_PASSWORD = os.getenv("WIFI_PASSWORD")
PICO_PORT = os.getenv("PICO_PORT", "auto")

# Buttons
PIN_BTN_A = os.getenv("PIN_BTN_A", "6")
PIN_BTN_B = os.getenv("PIN_BTN_B", "22")

# Display Config
PIN_DIN = os.getenv("PIN_DIN", "19")
PIN_CLK = os.getenv("PIN_CLK", "18")
PIN_CS = os.getenv("PIN_CS", "17")
PIN_DC = os.getenv("PIN_DC", "16")
PIN_RST = os.getenv("PIN_RST", "20")
WIDTH = os.getenv("WIDTH", "128")
HEIGHT = os.getenv("HEIGHT", "64")
TIMEZONE_OFFSET = os.getenv("TIMEZONE_OFFSET", "0")
MESSAGE_API_BASE_URL = os.getenv("MESSAGE_API_BASE_URL", "")
MESSAGE_API_PREFIX = os.getenv("MESSAGE_API_PREFIX", "/api/v1")
MESSAGE_API_TOKEN = os.getenv("MESSAGE_API_TOKEN", "")

class PicoManager:
    def __init__(self, port=PICO_PORT):
        self.port = port
        self.mpremote_base = ["uv", "run", "mpremote"]

    def _is_access_error(self, stderr):
        if not stderr:
            return False
        err = stderr.lower()
        return (
            "failed to access" in err
            or "could not open port" in err
            or "permission denied" in err
            or "file not found" in err
        )

    def _build_mpremote_cmd(self, args, timeout=3):
        # Always resolve the port late to avoid stale COM port issues after reset/re-enumeration.
        cmd = list(self.mpremote_base)
        if self.port == "auto":
            port_name = self._get_port(timeout=timeout)
            if port_name:
                cmd += ["connect", port_name]
        else:
            # Prefer configured port, but fallback to detected Pico port if configured one vanishes.
            configured_exists = self.port in [p.device for p in serial.tools.list_ports.comports()]
            if configured_exists:
                cmd += ["connect", self.port]
            else:
                fallback = self._get_port(timeout=timeout)
                if fallback:
                    logger.warning(f"Configured port {self.port} not found; using detected port {fallback}.")
                    cmd += ["connect", fallback]
                else:
                    cmd += ["connect", self.port]
        return cmd + args

    def _get_port(self, timeout=5):
        start_time = time.time()
        while time.time() - start_time < timeout:
            if self.port != "auto":
                # Check if specified port exists
                ports = [p.device for p in serial.tools.list_ports.comports()]
                if self.port in ports:
                    return self.port
            else:
                ports = list(serial.tools.list_ports.comports())
                for p in ports:
                    # Raspberry Pi Pico VID:PID (2e8a:0005)
                    if p.vid == 0x2e8a and p.pid == 0x0005:
                        return p.device
            
            time.sleep(0.5)
        
        # Final fallback if not auto and didn't find it yet, just return it and let Serial fail
        if self.port != "auto":
            return self.port
        return None

    def _run_command(self, args, capture_output=True):
        retries = 5
        last_error = None
        for attempt in range(1, retries + 1):
            cmd = self._build_mpremote_cmd(args, timeout=2)
            logger.debug(f"Running command (attempt {attempt}/{retries}): {' '.join(cmd)}")
            try:
                result = subprocess.run(cmd, capture_output=capture_output, text=True, check=True)
                if result.stdout:
                    logger.info(f"Command output: {result.stdout.strip()}")
                return result
            except subprocess.CalledProcessError as e:
                last_error = e
                logger.error(f"Command failed with exit code {e.returncode}")
                logger.error(f"Stderr: {e.stderr}")
                if attempt < retries and self._is_access_error(e.stderr):
                    time.sleep(0.4)
                    continue
                raise
        if last_error:
            raise last_error

    def erase(self):
        logger.info("Starting erase operation...")
        # Use a MicroPython script to recursively delete all files and directories.
        # This is more robust than parsing 'fs ls' and handles directories.
        erase_script = """
import os
def rm_rf(path):
    try:
        for entry in os.ilistdir(path):
            name = entry[0]
            is_dir = entry[1] & 0x4000
            full_path = (path + "/" + name) if path else name
            if is_dir:
                rm_rf(full_path)
                os.rmdir(full_path)
            else:
                os.remove(full_path)
    except Exception:
        pass
rm_rf('')
"""
        try:
            # We use exec to run the script on the Pico
            self._run_command(["exec", erase_script])
            logger.info("Erase operation completed.")
        except Exception as e:
            logger.error(f"Erase operation failed: {e}")

    def sync(self, full=False, skip_reset=False):
        logger.info(f"Starting {'FULL' if full else 'EFFICIENT'} sync operation...")
        
        # 1. Generate secrets.py locally
        secrets_content = f"""WIFI_SSID = '{WIFI_SSID}'
WIFI_PASSWORD = '{WIFI_PASSWORD}'

# Buttons
PIN_BTN_A = {PIN_BTN_A}
PIN_BTN_B = {PIN_BTN_B}

# Display Config
PIN_DIN = {PIN_DIN}
PIN_CLK = {PIN_CLK}
PIN_CS = {PIN_CS}
PIN_DC = {PIN_DC}
PIN_RST = {PIN_RST}
WIDTH = {WIDTH}
HEIGHT = {HEIGHT}
TIMEZONE_OFFSET = {TIMEZONE_OFFSET}
MESSAGE_API_BASE_URL = '{MESSAGE_API_BASE_URL}'
MESSAGE_API_PREFIX = '{MESSAGE_API_PREFIX}'
MESSAGE_API_TOKEN = '{MESSAGE_API_TOKEN}'
"""
        secrets_file = Path("firmware/secrets.py")
        secrets_file.write_text(secrets_content)
        logger.debug("Generated temporary secrets.py")

        # 2. Determine files to sync
        firmware_dir = Path("firmware")
        files_to_sync = []
        # ... (rest of the logic)

        if full:
            # Full sync: all .py files
            for p in firmware_dir.rglob("*.py"):
                files_to_sync.append(p.relative_to(firmware_dir))
        else:
            # Efficient sync: use git to find changes
            logger.info("Detecting changed files via Git...")
            try:
                # Changes in last commit + uncommitted changes
                changed = subprocess.check_output(
                    ["git", "diff", "--name-only", "HEAD~1"], text=True
                ).splitlines()
                # Untracked files
                untracked = subprocess.check_output(
                    ["git", "ls-files", "--others", "--exclude-standard"], text=True
                ).splitlines()
                
                all_changes = set(changed + untracked)
                
                for f in all_changes:
                    path = Path(f)
                    if path.parts[0] == "firmware" and path.suffix == ".py":
                        files_to_sync.append(path.relative_to(firmware_dir))
                
                # Always sync secrets.py (it's often ignored)
                if Path("secrets.py") not in files_to_sync:
                    files_to_sync.append(Path("secrets.py"))
                    
            except Exception as e:
                logger.warning(f"Git-based detection failed ({e}), falling back to full sync.")
                for p in firmware_dir.rglob("*.py"):
                    files_to_sync.append(p.relative_to(firmware_dir))

        if not files_to_sync:
            logger.info("No changes detected. Sync skipped.")
            return

        # 3. Perform Sync
        logger.info(f"Syncing {len(files_to_sync)} files to Pico...")
        for rel_path in files_to_sync:
            local_path = firmware_dir / rel_path
            remote_path = str(rel_path).replace("\\", "/") # Ensure unix-style paths for Pico
            
            # Ensure remote directory exists
            if "/" in remote_path:
                remote_dir = remote_path.rsplit("/", 1)[0]
                try:
                    self._run_command(["fs", "mkdir", f":{remote_dir}"])
                except:
                    pass # Dir likely exists
            
            logger.info(f" -> {remote_path}")
            self._run_command(["fs", "cp", str(local_path), f":{remote_path}"])

        logger.info("Sync operation completed.")
        
        if not skip_reset:
            # Soft reset to start the code
            logger.info("Resetting Pico...")
            self._run_command(["reset"])

    def rescue(self):
        """Rescue the Pico by stopping any running script and erasing it."""
        logger.info("Starting rescue operation...")
        # Send KeyboardInterrupt multiple times to break out of loops
        logger.info("Attempting to interrupt running script...")
        # mpremote handles this well with just connecting, but we can be explicit
        try:
            # We use 'exec' with a simple command to ensure we have control
            self._run_command(["exec", "import machine; print('Rescue active')"])
        except:
            logger.warning("Initial interrupt failed, trying harder...")
        
        self.erase()
        
        # Push a safe main.py
        safe_main = "print('Pico Rescued. Waiting for sync...')"
        temp_main = Path("temp_main.py")
        temp_main.write_text(safe_main)
        self._run_command(["fs", "cp", str(temp_main), ":main.py"])
        temp_main.unlink()
        
        logger.info("Rescue operation completed. Pico is in a clean state.")

    def restart(self):
        """Perform a soft reset on the Pico."""
        logger.info("Restarting Pico...")
        try:
            self._run_command(["reset"])
            logger.info("Pico restarted successfully.")
        except Exception as e:
            logger.error(f"Restart failed: {e}")

    def interactive_monitor(self, reboot_first=True):
        if reboot_first:
            self.restart()
            # Wait a bit for the device to actually reboot and the OS to register it
            time.sleep(1.0)

        logger.info("Starting Interactive Monitor...")
        logger.info("[s] Sync | [a] Rescue + Sync All | [r] Restart | [q] Quit")
        
        ser = None
        retry_count = 0
        max_retries = 10
        port_name = None
        
        while ser is None and retry_count < max_retries:
            if self.port != "auto":
                current_port = self.port
                if current_port not in [p.device for p in serial.tools.list_ports.comports()]:
                    detected = self._get_port(timeout=1)
                    if detected:
                        logger.warning(f"Configured port {self.port} not found; using detected port {detected}.")
                        current_port = detected
            else:
                current_port = self._get_port(timeout=2)

            if not current_port:
                retry_count += 1
                logger.debug(f"No Pico port found (attempt {retry_count}/{max_retries})")
                time.sleep(1.0)
                continue

            try:
                ser = serial.Serial(current_port, 115200, timeout=0.01)
                port_name = current_port
                logger.info(f"Interactive Monitor attached to {port_name}")
            except (serial.SerialException, PermissionError, FileNotFoundError) as e:
                retry_count += 1
                logger.debug(f"Port {current_port} busy or not found (attempt {retry_count}/{max_retries}): {e}")
                time.sleep(1.0)
        
        if not ser:
            logger.error(f"Failed to open port {port_name} after {max_retries} attempts.")
            return

        try:
            while True:
                # Read from serial
                if ser.in_waiting:
                    try:
                        data = ser.read(ser.in_waiting).decode('utf-8', errors='ignore')
                        print(data, end='', flush=True)
                    except Exception as e:
                        logger.error(f"Error reading from serial: {e}")

                # Check for key press
                if msvcrt.kbhit():
                    key = msvcrt.getch().decode('utf-8').lower()
                    if key == 'q':
                        print("\n")
                        logger.info("Exiting monitor...")
                        break
                    elif key == 's':
                        print("\n")
                        logger.info("Hot-key 's' detected: Syncing...")
                        ser.close()
                        try:
                            self.sync()
                        except Exception as e:
                            logger.error(f"Sync failed: {e}")
                        
                        # Wait and reopen (port can change after reset)
                        time.sleep(0.5)
                        ser = None
                        reopen_retries = 5
                        for _ in range(reopen_retries):
                            try:
                                refreshed = self._get_port(timeout=2) if self.port == "auto" else self.port
                                if refreshed not in [p.device for p in serial.tools.list_ports.comports()]:
                                    refreshed = self._get_port(timeout=2) or refreshed
                                ser = serial.Serial(refreshed, 115200, timeout=0.01)
                                port_name = refreshed
                                break
                            except:
                                time.sleep(0.5)
                        
                        if not ser:
                            logger.error("Could not reopen port after sync.")
                            break
                        logger.info("Resuming monitor...")
                    elif key == 'a':
                        print("\n")
                        logger.info("Hot-key 'a' detected: Rescue + Sync All...")
                        ser.close()
                        try:
                            self.rescue()
                            self.sync(full=True)
                        except Exception as e:
                            logger.error(f"Operation failed: {e}")
                        
                        # Wait and reopen (port can change after reset)
                        time.sleep(0.5)
                        ser = None
                        for _ in range(5):
                            try:
                                refreshed = self._get_port(timeout=2) if self.port == "auto" else self.port
                                if refreshed not in [p.device for p in serial.tools.list_ports.comports()]:
                                    refreshed = self._get_port(timeout=2) or refreshed
                                ser = serial.Serial(refreshed, 115200, timeout=0.01)
                                port_name = refreshed
                                break
                            except:
                                time.sleep(0.5)
                        if not ser:
                            logger.error("Could not reopen port after all.")
                            break
                        logger.info("Resuming monitor...")
                    elif key == 'r':
                        print("\n")
                        logger.info("Hot-key 'r' detected: Restarting...")
                        ser.close()
                        try:
                            self.restart()
                        except Exception as e:
                            logger.error(f"Restart failed: {e}")
                        
                        # Wait and reopen (port can change after reset)
                        time.sleep(1.0)
                        ser = None
                        for _ in range(5):
                            try:
                                refreshed = self._get_port(timeout=2) if self.port == "auto" else self.port
                                if refreshed not in [p.device for p in serial.tools.list_ports.comports()]:
                                    refreshed = self._get_port(timeout=2) or refreshed
                                ser = serial.Serial(refreshed, 115200, timeout=0.01)
                                port_name = refreshed
                                break
                            except:
                                time.sleep(0.5)
                        if not ser:
                            logger.error("Could not reopen port after restart.")
                            break
                        logger.info("Resuming monitor...")
                
                time.sleep(0.01)
        except KeyboardInterrupt:
            print("\n")
            logger.info("Monitor stopped by user.")
        except Exception as e:
            logger.error(f"Monitor error: {e}")
        finally:
            if ser and ser.is_open:
                ser.close()

def main():
    import argparse
    parser = argparse.ArgumentParser(description="Pico Management Utility")
    parser.add_argument("action", choices=["erase", "sync", "rescue", "monitor", "restart", "all"])
    parser.add_argument("--port", default=PICO_PORT, help="Serial port for Pico")
    parser.add_argument("--open-logs", action="store_true", help="Open log file after sync")
    parser.add_argument("--full", action="store_true", help="Force a full sync of all files")
    parser.add_argument("--monitor", action="store_true", help="Start interactive monitor after action")

    args = parser.parse_args()
    manager = PicoManager(port=args.port)

    try:
        if args.action == "erase":
            manager.erase()
        elif args.action == "sync":
            manager.sync(full=args.full, skip_reset=args.monitor)
            if args.open_logs:
                os.system(f"start {log_file}")
            if args.monitor:
                manager.interactive_monitor(reboot_first=True)
        elif args.action == "rescue":
            manager.rescue()
        elif args.action == "monitor":
            manager.interactive_monitor(reboot_first=False)
        elif args.action == "restart":
            manager.restart()
        elif args.action == "all":
            manager.rescue()
            manager.sync(full=True, skip_reset=args.monitor)
            if args.monitor:
                manager.interactive_monitor(reboot_first=True)
    except Exception as e:
        logger.critical(f"Operation failed: {e}", exc_info=True)
        sys.exit(1)

if __name__ == "__main__":
    main()
