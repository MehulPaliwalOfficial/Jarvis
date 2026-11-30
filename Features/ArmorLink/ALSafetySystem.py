class SafetySystem:
    def check(self, command):
        dangerous = ["overload", "self-destruct", "burn", "max power"]

        if any(word in command.lower() for word in dangerous):
            return False

        return True