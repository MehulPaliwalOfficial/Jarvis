import os
import platform
import subprocess


class SystemControl:
    def __init__(self, safe_mode=True):
        self.os_name = platform.system()
        self.safe_mode = safe_mode

    # -----------------------------
    # 🖥️ POWER CONTROL
    # -----------------------------
    def shutdown(self):
        if self.safe_mode:
            return "⚠️ Safe Mode ON: Shutdown blocked"

        try:
            if self.os_name == "Windows":
                os.system("shutdown /s /t 1")
            elif self.os_name in ["Linux", "Darwin"]:
                os.system("shutdown now")

            return "Shutting down system..."
        except Exception as e:
            return f"Shutdown error: {e}"

    def restart(self):
        if self.safe_mode:
            return "⚠️ Safe Mode ON: Restart blocked"

        try:
            if self.os_name == "Windows":
                os.system("shutdown /r /t 1")
            else:
                os.system("reboot")

            return "Restarting system..."
        except Exception as e:
            return f"Restart error: {e}"

    def sleep(self):
        try:
            if self.os_name == "Windows":
                os.system("rundll32.exe powrprof.dll,SetSuspendState 0,1,0")
            elif self.os_name == "Linux":
                os.system("systemctl suspend")

            return "System going to sleep..."
        except Exception as e:
            return f"Sleep error: {e}"

    # -----------------------------
    # 📂 APPLICATION CONTROL
    # -----------------------------
    def open_app(self, app_name):
        try:
            if self.os_name == "Windows":
                # Try direct open
                try:
                    os.startfile(app_name)
                except:
                    # fallback via subprocess
                    subprocess.Popen(app_name, shell=True)

            elif self.os_name == "Darwin":
                subprocess.call(["open", app_name])

            elif self.os_name == "Linux":
                subprocess.call([app_name])

            return f"Opening {app_name}..."

        except Exception as e:
            return f"Error opening {app_name}: {e}"

    def close_app(self, app_name):
        try:
            if self.os_name == "Windows":
                os.system(f"taskkill /im {app_name} /f")
            else:
                os.system(f"pkill {app_name}")

            return f"Closing {app_name}..."

        except Exception as e:
            return f"Error closing {app_name}: {e}"

    # -----------------------------
    # 🔊 VOLUME CONTROL (ADVANCED)
    # -----------------------------
    def set_volume(self, level):
        """
        level: 0–100
        """
        try:
            level = max(0, min(100, int(level)))

            if self.os_name == "Windows":
                from ctypes import cast, POINTER
                from comtypes import CLSCTX_ALL
                from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume

                devices = AudioUtilities.GetSpeakers()
                interface = devices.Activate(
                    IAudioEndpointVolume._iid_, CLSCTX_ALL, None
                )
                volume = cast(interface, POINTER(IAudioEndpointVolume))

                volume.SetMasterVolumeLevelScalar(level / 100, None)

            elif self.os_name == "Linux":
                os.system(f"amixer set Master {level}%")

            elif self.os_name == "Darwin":
                os.system(f"osascript -e 'set volume output volume {level}'")

            return f"Volume set to {level}%"

        except ImportError:
            return "❌ Missing dependency: install 'pycaw' using pip"
        except Exception as e:
            return f"Volume error: {e}"

    def mute(self):
        try:
            if self.os_name == "Windows":
                from ctypes import cast, POINTER
                from comtypes import CLSCTX_ALL
                from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume

                devices = AudioUtilities.GetSpeakers()
                interface = devices.Activate(
                    IAudioEndpointVolume._iid_, CLSCTX_ALL, None
                )
                volume = cast(interface, POINTER(IAudioEndpointVolume))

                volume.SetMute(1, None)

            elif self.os_name == "Linux":
                os.system("amixer set Master mute")

            return "System muted"

        except Exception as e:
            return f"Mute error: {e}"

    def unmute(self):
        try:
            if self.os_name == "Windows":
                from ctypes import cast, POINTER
                from comtypes import CLSCTX_ALL
                from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume

                devices = AudioUtilities.GetSpeakers()
                interface = devices.Activate(
                    IAudioEndpointVolume._iid_, CLSCTX_ALL, None
                )
                volume = cast(interface, POINTER(IAudioEndpointVolume))

                volume.SetMute(0, None)

            elif self.os_name == "Linux":
                os.system("amixer set Master unmute")

            return "System unmuted"

        except Exception as e:
            return f"Unmute error: {e}"

    # -----------------------------
    # ⚙️ SYSTEM INFO
    # -----------------------------
    def system_info(self):
        try:
            return {
                "OS": self.os_name,
                "Platform": platform.platform(),
                "Processor": platform.processor(),
                "CPU Cores": os.cpu_count()
            }
        except Exception as e:
            return f"System info error: {e}"


# -----------------------------
# 🚀 STANDALONE TEST
# -----------------------------
if __name__ == "__main__":
    sc = SystemControl(safe_mode=True)

    print("\n--- SYSTEM INFO ---")
    print(sc.system_info())

    print("\n--- TESTING APPS ---")
    print(sc.open_app("word"))

    print("\n--- TESTING VOLUME ---")
    print(sc.set_volume(30))

    #print("\n--- TESTING MUTE ---")
    #print(sc.mute())