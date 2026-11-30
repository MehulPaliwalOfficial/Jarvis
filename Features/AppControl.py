import os
import platform


class SystemControl:
    def __init__(self, safe_mode=True):
        self.os_name = platform.system()
        self.safe_mode = safe_mode

    # -----------------------------
    # 🧠 INTERNAL: Confirmation Wrapper
    # -----------------------------
    def _require_confirmation(self, action, force):
        if self.safe_mode and not force:
            return f"CONFIRM_{action.upper()}"
        return None

    # -----------------------------
    # 🖥️ POWER CONTROL
    # -----------------------------
    def shutdown(self, force=False):
        check = self._require_confirmation("shutdown", force)
        if check:
            return check

        try:
            if self.os_name == "Windows":
                os.system("shutdown /s /t 1")
            else:
                os.system("shutdown now")

            return "Shutting down system..."
        except Exception as e:
            return f"Shutdown error: {e}"

    def restart(self, force=False):
        check = self._require_confirmation("restart", force)
        if check:
            return check

        try:
            if self.os_name == "Windows":
                os.system("shutdown /r /t 1")
            else:
                os.system("reboot")

            return "Restarting system..."
        except Exception as e:
            return f"Restart error: {e}"

    def sleep(self, force=False):
        check = self._require_confirmation("sleep", force)
        if check:
            return check

        try:
            if self.os_name == "Windows":
                os.system("rundll32.exe powrprof.dll,SetSuspendState 0,1,0")
            else:
                os.system("systemctl suspend")

            return "System going to sleep..."
        except Exception as e:
            return f"Sleep error: {e}"

    # -----------------------------
    # 🔊 VOLUME CONTROL
    # -----------------------------
    def _get_volume_interface(self):
        from ctypes import cast, POINTER
        from comtypes import CLSCTX_ALL
        from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume

        devices = AudioUtilities.GetSpeakers()

        interface = devices.Activate(
            IAudioEndpointVolume._iid_,
            CLSCTX_ALL,
            None
        )

        volume = cast(interface, POINTER(IAudioEndpointVolume))
        return volume

    def set_volume(self, level):
        try:
            level = max(0, min(100, int(level)))

            if self.os_name == "Windows":
                volume = self._get_volume_interface()
                volume.SetMasterVolumeLevelScalar(level / 100, None)

            return f"Volume set to {level}%"

        except ImportError:
            return "❌ Install dependencies: pip install pycaw==20181226 comtypes"
        except Exception as e:
            return f"Volume error: {e}"

    def volume_up(self, step=10):
        try:
            if self.os_name == "Windows":
                volume = self._get_volume_interface()
                current = volume.GetMasterVolumeLevelScalar()
                new = min(1.0, current + step / 100)
                volume.SetMasterVolumeLevelScalar(new, None)
                return f"Volume increased to {int(new * 100)}%"

        except Exception as e:
            return f"Volume up error: {e}"

    def volume_down(self, step=10):
        try:
            if self.os_name == "Windows":
                volume = self._get_volume_interface()
                current = volume.GetMasterVolumeLevelScalar()
                new = max(0.0, current - step / 100)
                volume.SetMasterVolumeLevelScalar(new, None)
                return f"Volume decreased to {int(new * 100)}%"

        except Exception as e:
            return f"Volume down error: {e}"

    def mute(self):
        try:
            if self.os_name == "Windows":
                volume = self._get_volume_interface()
                volume.SetMute(1, None)

            return "System muted"

        except Exception as e:
            return f"Mute error: {e}"

    def unmute(self):
        try:
            if self.os_name == "Windows":
                volume = self._get_volume_interface()
                volume.SetMute(0, None)

            return "System unmuted"

        except Exception as e:
            return f"Unmute error: {e}"


# -----------------------------
# 🚀 STANDALONE TEST
# -----------------------------
if __name__ == "__main__":
    sc = SystemControl(safe_mode=True)

    print("\n--- TESTING CONFIRMATION FLOW ---")

    result = sc.shutdown()
    if result == "CONFIRM_SHUTDOWN":
        print("⚠️ Confirm shutdown? (yes/no)")
        confirm = input("> ")

        if confirm.lower() in ["yes", "y"]:
            print(sc.shutdown(force=True))
        else:
            print("Shutdown cancelled")

    print("\n--- TESTING RESTART ---")
    print(sc.restart())

    print("\n--- TESTING SLEEP ---")
    print(sc.sleep())

    print("\n--- TESTING VOLUME ---")
    print(sc.set_volume(30))
    print(sc.volume_up())
    print(sc.volume_down())