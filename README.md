# Termux System Dashboard

A simple Python-based system information dashboard for Termux users. It provides quick access to system, battery, storage, and network information.

## Features

- **System Info**: Get kernel version, architecture, and hostname.
- **Battery Status**: Monitor battery percentage and power source.
- **Storage Usage**: Check disk space availability and usage.
- **Network Info**: View local and public IP addresses.

## Installation

1. Open Termux.
2. Install Python and necessary build dependencies (required for `psutil`):
   ```bash
   pkg update && pkg upgrade
   pkg install python clang make python-dev
   ```
3. Clone or download this repository.
4. Install the required Python libraries:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

Run the dashboard with the following command:
```bash
python termux_info.py
```

## Disclaimer

This tool is for educational and informational purposes only. Use it responsibly.
