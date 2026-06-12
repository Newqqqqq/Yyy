import os
import platform
import psutil
import requests
import socket

def get_system_info():
    """Returns basic system information."""
    return {
        "OS": platform.system(),
        "Release": platform.release(),
        "Architecture": platform.machine(),
        "Processor": platform.processor(),
        "Hostname": socket.gethostname()
    }

def get_battery_info():
    """Returns battery status if available."""
    try:
        battery = psutil.sensors_battery()
        if battery:
            return {
                "Percent": battery.percent,
                "Power Plugged": battery.power_plugged,
                "Time Left (mins)": round(battery.secsleft / 60, 2) if battery.secsleft != -1 else "N/A"
            }
        return "No battery detected"
    except Exception as e:
        return f"Error retrieving battery info: {e}"

def get_storage_info():
    """Returns storage usage for the root directory."""
    usage = psutil.disk_usage('/')
    return {
        "Total (GB)": round(usage.total / (1024**3), 2),
        "Used (GB)": round(usage.used / (1024**3), 2),
        "Free (GB)": round(usage.free / (1024**3), 2),
        "Percentage": usage.percent
    }

def get_network_info():
    """Returns local and public IP addresses."""
    local_ip = "N/A"
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        local_ip = s.getsockname()[0]
        s.close()
    except Exception:
        local_ip = "Disconnected"

    public_ip = "N/A"
    try:
        response = requests.get('https://api.ipify.org', timeout=5)
        if response.status_code == 200:
            public_ip = response.text
    except Exception:
        public_ip = "Unavailable"

    return {
        "Local IP": local_ip,
        "Public IP": public_ip
    }

def display_info():
    """Prints the gathered information to the console."""
    print("="*30)
    print(" TERMUX SYSTEM DASHBOARD ")
    print("="*30)

    print("\n[SYSTEM INFO]")
    for k, v in get_system_info().items():
        print(f"{k}: {v}")

    print("\n[BATTERY STATUS]")
    batt = get_battery_info()
    if isinstance(batt, dict):
        for k, v in batt.items():
            print(f"{k}: {v}")
    else:
        print(batt)

    print("\n[STORAGE USAGE]")
    for k, v in get_storage_info().items():
        print(f"{k}: {v}")

    print("\n[NETWORK INFO]")
    for k, v in get_network_info().items():
        print(f"{k}: {v}")
    print("="*30)

if __name__ == "__main__":
    display_info()
