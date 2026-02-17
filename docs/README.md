# SSD1306 Messages - Pico UI Framework

A MicroPython-based framework for the Raspberry Pi Pico and SSD1306 OLED displays. This project features a modular UI engine, custom templating, and a robust management utility for seamless deployment.

## Description

This project provides a structured way to build multi-view applications on MicroPython. It includes:
- **Modular UI Engine**: Component-based architecture (Text, Rect, Icons, ProgressBars).
- **Templating Engine**: Dynamic text updates using `{{key}}` syntax.
- **Pico Manager**: A local Python utility to sync, erase, and rescue the Pico via `mpremote`.
- **Hardware Optimized**: Custom SPI handling and `SoftSPI` implementation to avoid pin conflicts.

## Installation

1.  **Prerequisites**:
    - Install [uv](https://github.com/astral-sh/uv).
    - Raspberry Pi Pico with MicroPython installed.
    - SSD1306 OLED display (SPI version).

2.  **Clone the repository**:
    ```bash
    git clone <repository-url>
    cd ssd1306_messages
    ```

3.  **Environment Setup**:
    Create a `.env` file in the root directory:
    ```env
    WIFI_SSID="Your_SSID"
    WIFI_PASSWORD="Your_Password"
    PICO_PORT="COM12"  # or auto
    # Pin Config (Default for SPI0)
    PIN_DIN=19
    PIN_CLK=18
    PIN_CS=17
    PIN_DC=16
    PIN_RST=20
    MESSAGE_API_BASE_URL="http://192.168.1.10:8000"
    MESSAGE_API_PREFIX="/api/v1"
    MESSAGE_API_TOKEN="your-plaintext-api-token"
    ```

4.  **Install dependencies**:
    ```bash
    uv sync
    ```

## Usage

Use the `pico` command to manage your device:

- **Full Setup**: Clean the Pico and sync all firmware:
  ```bash
  uv run pico all
  ```
- **Sync Only**: Update firmware files:
  ```bash
  uv run pico sync
  ```
- **Erase**: Recursively delete all files on the Pico:
  ```bash
  uv run pico erase
  ```
- **Monitor**: Open the serial REPL:
  ```bash
  uv run pico monitor
  ```

## Contributing

Contributions are welcome! Please open an issue or submit a pull request for any improvements, such as new UI primitives or hardware drivers.

## License

This project is licensed under the MIT License.
