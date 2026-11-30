class DeviceRegistry:
    def __init__(self):
        self.devices = {}
        self.profiles = {}

    def register(self, device_id, device_type, capabilities, connection):
        self.devices[device_id] = {
            "type": device_type,
            "capabilities": capabilities,
            "connection": connection,
            "status": "disconnected"
        }

        self.profiles[device_id] = {
            "usage": [],
            "last_commands": []
        }

    def get(self, device_id):
        return self.devices.get(device_id)

    def get_profile(self, device_id):
        return self.profiles.get(device_id)