class ExecutionEngine:
    def execute(self, connection, command):
        connection.send(command)