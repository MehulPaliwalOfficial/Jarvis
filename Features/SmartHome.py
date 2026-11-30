import json
from datetime import datetime


def speak(text):
    print(f"[Jarvis]: {text}")


class SmartHome:
    def __init__(self):
        self.file = "Data/SmartHome.json"
        self.state = self.load_data()

    # -------------------- CORE CONTROL --------------------

    def turn_on(self, device):
        self.state[device] = "on"
        self.save_data()
        speak(f"{device} turned on")

    def turn_off(self, device):
        self.state[device] = "off"
        self.save_data()
        speak(f"{device} turned off")

    def toggle(self, device):
        current = self.state.get(device, "off")
        new = "off" if current == "on" else "on"

        self.state[device] = new
        self.save_data()

        speak(f"{device} turned {new}")

    def status(self, device=None):
        if device:
            state = self.state.get(device, "unknown")
            speak(f"{device} is {state}")
        else:
            for d, s in self.state.items():
                print(f"{d}: {s}")

    # -------------------- SCENES --------------------

    def run_scene(self, scene_name):
        scenes = self.state.get("scenes", {})

        if scene_name not in scenes:
            speak("Scene not found")
            return

        speak(f"Activating {scene_name}")

        for device, state in scenes[scene_name].items():
            self.state[device] = state

        self.save_data()

    def add_scene(self, name, config: dict):
        if "scenes" not in self.state:
            self.state["scenes"] = {}

        self.state["scenes"][name] = config
        self.save_data()

        speak(f"Scene {name} saved")

    # -------------------- CONTEXT-AWARE MODE --------------------

    def auto_mode(self):
        hour = datetime.now().hour

        if hour < 12:
            self.turn_on("lights")

        elif hour < 18:
            self.turn_off("lights")

        else:
            self.turn_on("lights")
            self.turn_on("lamp")

    # -------------------- STORAGE --------------------

    def load_data(self):
        try:
            with open(self.file, "r") as f:
                return json.load(f)
        except:
            return {}

    def save_data(self):
        with open(self.file, "w") as f:
            json.dump(self.state, f, indent=4)


# -------------------- TEST --------------------
if __name__ == "__main__":
    sh = SmartHome()

    sh.turn_on("lights")
    sh.turn_off("fan")

    sh.add_scene("movie_mode", {
        "lights": "off",
        "lamp": "on"
    })

    sh.run_scene("movie_mode")

    sh.status()