import json
import time
from datetime import datetime, timedelta

class TaskScheduler:

    def __init__(self):
        self.file = "Data/Tasks.json"

    def load_tasks(self):
        try:
            with open(self.file, "r") as f:
                return json.load(f)
        except:
            return []

    def save_tasks(self, tasks):
        with open(self.file, "w") as f:
            json.dump(tasks, f, indent=4)

    def add_task(self, task):
        tasks = self.load_tasks()
        task["created_at"] = str(datetime.now())
        tasks.append(task)
        self.save_tasks(tasks)

    def run(self, callback):
        print("⚙️ Scheduler Running...")

        while True:
            tasks = self.load_tasks()
            now = datetime.now()

            for task in tasks[:]:

                if task["type"] == "daily":
                    if now.strftime("%H:%M") == task["time"]:
                        callback(task)
                        time.sleep(60)

                elif task["type"] == "weekly":
                    if now.weekday() in task["days"] and now.strftime("%H:%M") == task["time"]:
                        callback(task)
                        time.sleep(60)

                elif task["type"] == "delay":
                    created = datetime.fromisoformat(task["created_at"])
                    if now >= created + timedelta(minutes=task["minutes"]):
                        callback(task)
                        tasks.remove(task)
                        self.save_tasks(tasks)

                elif task["type"] == "one_time":
                    if now >= datetime.fromisoformat(task["datetime"]):
                        callback(task)
                        tasks.remove(task)
                        self.save_tasks(tasks)

            time.sleep(10)