import json
import os


class Memory:
    def __init__(self):
        self.file = "Data/AIStudioMemory.json"
        os.makedirs("Data", exist_ok=True)

        if not os.path.exists(self.file):
            with open(self.file, "w") as f:
                json.dump([], f)

    def save_project(self, plan, architecture, path):
        with open(self.file, "r") as f:
            data = json.load(f)

        data.append({
            "goal": plan["goal"],
            "domain": plan["domain"],
            "complexity": plan["complexity"],
            "stack": architecture["stack"]
        })

        with open(self.file, "w") as f:
            json.dump(data, f, indent=4)