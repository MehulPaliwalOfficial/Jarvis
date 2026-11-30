import os
import json
import psutil

# =========================
# 📁 PATH SETUP
# =========================
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONFIG_PATH = os.path.join(BASE_DIR, "Data", "Config.json")

# =========================
# ⚡ CACHE CONFIG (OPTIMIZED)
# =========================
_THRESHOLDS = None

def Load_Hardware_Thresholds():
    global _THRESHOLDS

    if _THRESHOLDS:
        return _THRESHOLDS

    try:
        with open(CONFIG_PATH, "r") as file:
            config = json.load(file)
            _THRESHOLDS = (
                config.get("cpu_critical_threshold_percent", 85),
                config.get("battery_warning_level", 20)
            )
    except:
        _THRESHOLDS = (85, 20)

    return _THRESHOLDS


# =========================
# 🔋 BATTERY STATUS
# =========================
def Check_Battery_Status(mode="jarvis"):
    battery = psutil.sensors_battery()
    _, warn_level = Load_Hardware_Thresholds()

    if battery is None:
        return "No battery detected." if mode != "jarvis" else \
            "No localized battery matrix detected, Sir. Running on direct power."

    percent = battery.percent
    plugged = battery.power_plugged

    if mode == "raw":
        return {"battery": percent, "plugged": plugged}

    if plugged:
        if percent == 100:
            return "Battery fully charged at 100%." if mode != "jarvis" else \
                "Power cells fully saturated at 100 percent, Sir."
        return f"Charging at {percent}%." if mode != "jarvis" else \
            f"Internal power array charging at {percent} percent, Sir."

    else:
        if percent <= warn_level:
            return f"Low battery: {percent}%." if mode != "jarvis" else \
                f"Critical power alert! Battery at {percent} percent, Sir."

        return f"Battery at {percent}%." if mode != "jarvis" else \
            f"Running on battery reserves at {percent} percent, Sir."


# =========================
# 🧠 CPU LOAD
# =========================
def Check_CPU_Load(mode="jarvis"):
    cpu = psutil.cpu_percent(interval=None)
    critical, _ = Load_Hardware_Thresholds()

    if mode == "raw":
        return {"cpu": cpu}

    if cpu >= critical:
        return f"CPU critical at {cpu}%!" if mode != "jarvis" else \
            f"Warning Sir, CPU load critical at {cpu} percent."

    elif cpu >= 50:
        return f"CPU moderate at {cpu}%." if mode != "jarvis" else \
            f"Processing load moderate at {cpu} percent, Sir."

    return f"CPU stable at {cpu}%." if mode != "jarvis" else \
        f"Processing cores stable at {cpu} percent, Sir."


# =========================
# 💾 RAM STATUS
# =========================
def Check_RAM_Allocation(mode="jarvis"):
    mem = psutil.virtual_memory()
    percent = mem.percent
    available_gb = round(mem.available / (1024 ** 3), 2)

    if mode == "raw":
        return {"ram_percent": percent, "available_gb": available_gb}

    if percent >= 80:
        return f"RAM high usage: {percent}%." if mode != "jarvis" else \
            f"Memory saturation at {percent} percent, only {available_gb}GB free, Sir."

    return f"RAM usage {percent}%." if mode != "jarvis" else \
        f"Memory stable at {percent} percent with {available_gb}GB free, Sir."


# =========================
# 💽 DISK STATUS
# =========================
def Check_Disk_Usage(mode="jarvis"):
    disk = psutil.disk_usage('/')
    percent = disk.percent

    if mode == "raw":
        return {"disk": percent}

    if percent >= 85:
        return f"Disk nearly full at {percent}%." if mode != "jarvis" else \
            f"Storage capacity critical at {percent} percent, Sir."

    return f"Disk usage {percent}%." if mode != "jarvis" else \
        f"Storage stable at {percent} percent utilization, Sir."


# =========================
# 🧾 FULL SYSTEM REPORT
# =========================
def Run_Full_Hardware_Diagnostic(mode="jarvis"):
    if mode == "raw":
        return {
            "battery": Check_Battery_Status("raw"),
            "cpu": Check_CPU_Load("raw"),
            "ram": Check_RAM_Allocation("raw"),
            "disk": Check_Disk_Usage("raw")
        }

    parts = [
        "Running full system diagnostic." if mode != "jarvis"
        else "Executing full-spectrum diagnostic sweep, Sir.",

        Check_Battery_Status(mode),
        Check_CPU_Load(mode),
        Check_RAM_Allocation(mode),
        Check_Disk_Usage(mode)
    ]

    return " ".join(parts)


# =========================
# 🧪 TEST MODE
# =========================
if __name__ == "__main__":
    print("=== Jarvis Armor Telemetry Suite Active ===\n")

    print("🔋 Battery:")
    print(Check_Battery_Status())

    print("\n🧠 CPU:")
    print(Check_CPU_Load())

    print("\n💾 RAM:")
    print(Check_RAM_Allocation())

    print("\n💽 Disk:")
    print(Check_Disk_Usage())

    print("\n" + "-" * 50)
    print("\n📋 FULL REPORT:\n")
    print(Run_Full_Hardware_Diagnostic())