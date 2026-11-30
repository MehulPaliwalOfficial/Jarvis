import json
import os
from datetime import datetime

# Optional voice hook (safe fallback)
def speak(text):
    print(f"[Jarvis]: {text}")


class SmartActions:
    def __init__(self):
        self.actions_file = "Data/SmartActions.json"
        self.memory_file = "Data/SmartActionsMemory.json"

        self.actions = self.load_json(self.actions_file)
        self.memory = self.load_json(self.memory_file, default={
            "usage": {},
            "learned_actions": {}
        })

        self.runtime_context = {}

    # -------------------- CORE --------------------

    def execute(self, name: str, context: dict = None):
        key = name.lower().replace(" ", "_")
        self.runtime_context = context or {}

        # 1. Learned Actions (AI-like behavior)
        if key in self.memory["learned_actions"]:
            data = self.memory["learned_actions"][key]

            for step in data.get("actions", []):
                self.run_step(step)

            self.track_usage(key)
            return

        # 2. Base Actions
        if key in self.actions:
            data = self.actions[key]

            for line in data.get("speak", []):
                speak(self.format_text(line))

            for step in data.get("actions", []):
                self.run_step(step)

            self.track_usage(key)
            return

        print("[SmartActions] Not found:", key)

    # -------------------- ACTION ENGINE --------------------

    def run_step(self, step: str):
        if step.startswith("open:"):
            app = step.split(":", 1)[1]
            print(f"[Action] Opening {app}")
            os.system(f"start {app}")

        elif step.startswith("say:"):
            msg = step.split(":", 1)[1]
            speak(self.format_text(msg))

        elif step.startswith("wait:"):
            sec = int(step.split(":")[1])
            import time
            time.sleep(sec)

        elif step.startswith("url:"):
            url = step.split(":", 1)[1]
            print(f"[Action] Opening URL: {url}")
            os.system(f"start {url}")

        else:
            print(f"[Unknown Step] {step}")

    # -------------------- SELF LEARNING --------------------

    def learn(self, name: str, steps: list):
        key = name.lower().replace(" ", "_")

        self.memory["learned_actions"][key] = {
            "actions": steps,
            "created": datetime.now().isoformat()
        }

        self.save_json(self.memory_file, self.memory)
        print(f"[SmartActions] Learned new action: {key}")

    # -------------------- CONTEXT SYSTEM --------------------

    def build_context(self):
        now = datetime.now()

        ctx = {
            "time": now.strftime("%H:%M"),
            "hour": now.hour,
            "day": now.strftime("%A"),
        }

        # Merge external context (from Main later)
        ctx.update(self.runtime_context)

        # Time of day logic
        if ctx["hour"] < 12:
            ctx["time_of_day"] = "morning"
        elif ctx["hour"] < 18:
            ctx["time_of_day"] = "afternoon"
        else:
            ctx["time_of_day"] = "evening"

        return ctx

    def format_text(self, text: str):
        try:
            return text.format(**self.build_context())
        except:
            return text

    # -------------------- USAGE TRACKING --------------------

    def track_usage(self, key):
        usage = self.memory["usage"]
        usage[key] = usage.get(key, 0) + 1
        self.save_json(self.memory_file, self.memory)

    # -------------------- JSON HANDLING --------------------

    def load_json(self, path, default=None):
        try:
            with open(path, "r") as f:
                return json.load(f)
        except:
            return default if default else {}

    def save_json(self, path, data):
        with open(path, "w") as f:
            json.dump(data, f, indent=4)


# -------------------- TEST BLOCK (TEMP) --------------------
if __name__ == "__main__":
    sa = SmartActions()

    print("\n--- TEST RUN ---\n")

    sa.execute("start coding")

    print("\n--- LEARNING TEST ---\n")

    sa.learn("night routine", [
        "say:Good {time_of_day}, starting night routine",
        "open:notepad",
        "wait:2",
        "say:Relax and unwind"
    ])

    sa.execute("night routine")