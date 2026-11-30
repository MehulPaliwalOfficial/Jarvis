import os
from .Reasoner import Reasoner


class Improver:
    def __init__(self):
        self.reasoner = Reasoner()

    def improve(self, path, last_output=""):
        for root, _, files in os.walk(path):
            for file in files:
                full = os.path.join(root, file)

                with open(full, "r") as f:
                    code = f.read()

                issues = self.reasoner.analyze_code(code, last_output)
                fixed = self.reasoner.suggest_fix(code, issues)

                with open(full, "w") as f:
                    f.write(fixed)