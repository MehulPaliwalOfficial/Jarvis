from .DeviceManager import DeviceManager
from .Executor import Executor


class HardwareController:
    def __init__(self):
        self.device_manager = DeviceManager()
        self.executor = Executor()

    def execute(self, device_id, command):
        device = self.device_manager.get_device(device_id)

        if not device:
            return {"status": "error", "message": "Device not found"}

        result = self.executor.execute(device, command)

        return {
            "status": "success",
            "device": device_id,
            "result": result
        }