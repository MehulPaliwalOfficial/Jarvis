import json
from datetime import datetime

class EventMemory:

    def __init__(self):
        self.file = "Data/AutomationMemory.json"

    def load(self):
        try:
            with open(self.file, "r") as f:
                return json.load(f)
        except:
            return {}

    def save(self, data):
        with open(self.file, "w") as f:
            json.dump(data, f, indent=4)

    def remember(self, command, task):
        data = self.load()
        data["last_command"] = command
        data["last_task"] = task
        data["timestamp"] = str(datetime.now())
        self.save(data)

    def recall_last(self):
        return self.load().get("last_task")

    def is_context_command(self, command):
        return any(p in command.lower() for p in [
            "do that again",
            "repeat that",
            "remind me later"
        ])