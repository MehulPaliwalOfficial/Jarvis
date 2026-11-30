class ConnectionManager:
    def __init__(self):
        self.active = {}

    def connect(self, device_id, connection):
        connection.connect()
        self.active[device_id] = connection

    def get(self, device_id):
        return self.active.get(device_id)