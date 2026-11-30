from .BaseCapability import BaseCapability

class ExampleCapability(BaseCapability):

    def __init__(self):
        super().__init__("example")

    def execute(self, task):
        print("[ExampleCapability] Running...")
        return f"Processed task: {task}"