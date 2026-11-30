import sys
import os

if __name__ == "__main__":
    BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../"))
    if BASE_DIR not in sys.path:
        sys.path.append(BASE_DIR)

from Features.Automation.TaskParser import TaskParser
from Features.Automation.TaskScheduler import TaskScheduler
from Features.Automation.EventMemory import EventMemory



class AutomationEngine:

    def __init__(self):
        self.parser = TaskParser()
        self.scheduler = TaskScheduler()
        self.memory = EventMemory()

    def handle_command(self, command):

        # 🧠 Context-based reuse
        if self.memory.is_context_command(command):
            task = self.memory.recall_last()
            if task:
                self.scheduler.add_task(task)
                print("🔁 Reused last task")
                return True

        # 🧠 Parse new command
        task = self.parser.parse(command)

        if task:
            self.scheduler.add_task(task)

            # store memory
            self.memory.remember(command, task)

            print("✅ Automation task added")
            return True

        return False
    
