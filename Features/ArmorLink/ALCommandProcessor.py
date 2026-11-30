class CommandProcessor:
    def interpret(self, command, capabilities):
        for cap in capabilities:
            if cap.lower() in command.lower():
                return cap
        return command