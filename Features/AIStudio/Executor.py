import subprocess
import os


class Executor:
    def run(self, path):
        print("⚡ Executing project...")

        for file in os.listdir(path):
            if file.endswith(".py"):
                try:
                    result = subprocess.run(
                        ["python", os.path.join(path, file)],
                        capture_output=True,
                        text=True
                    )
                    return result.stdout + result.stderr
                except Exception as e:
                    return str(e)

        return "No executable file found"