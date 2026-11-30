import time


class LearningEngine:
    def learn(self, profile, command):
        profile["usage"].append({
            "command": command,
            "time": time.ctime()
        })

        profile["last_commands"].append(command)

        if len(profile["last_commands"]) > 10:
            profile["last_commands"].pop(0)

    def suggest(self, profile):
        if not profile["last_commands"]:
            return None

        last = profile["last_commands"][-1]

        suggestions = {
            "start": "stop",
            "open": "close",
            "move forward": "stop"
        }

        return suggestions.get(last.lower())