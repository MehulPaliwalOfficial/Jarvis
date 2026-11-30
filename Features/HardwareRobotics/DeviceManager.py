import json
import os


class DeviceManager:
    def __init__(self):
        self.file_path = "Data/HardwareDevices.json"
        self.devices = self.load_devices()

    def load_devices(self):
        if not os.path.exists(self.file_path):
            return []

        with open(self.file_path, "r") as f:
            return json.load(f)

    def save_devices(self):
        with open(self.file_path, "w") as f:
            json.dump(self.devices, f, indent=4)

    def add_device(self, name, dtype, conn_type, address, commands):
        device = {
            "name": name,
            "type": dtype,
            "connection": conn_type,
            "address": address,
            "commands": commands
        }

        self.devices.append(device)
        self.save_devices()

    def get_device(self, name):
        for d in self.devices:
            if d["name"].lower() == name.lower():
                return d
        return None