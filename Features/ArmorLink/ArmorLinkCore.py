from Features.ArmorLink.ALDeviceRegistry import DeviceRegistry
from Features.ArmorLink.ALConnectionManager import ConnectionManager
from Features.ArmorLink.ALCommandProcessor import CommandProcessor
from Features.ArmorLink.ALExecutionEngine import ExecutionEngine
from Features.ArmorLink.ALFeedbackSystem import FeedbackSystem
from Features.ArmorLink.ALSafetySystem import SafetySystem
from Features.ArmorLink.ALLearningEngine import LearningEngine
from Features.HardwareRobotics.Controller import HardwareController


class ArmorLink:
    def __init__(self):
        self.registry = DeviceRegistry()
        self.conn_manager = ConnectionManager()
        self.processor = CommandProcessor()
        self.executor = ExecutionEngine()
        self.feedback = FeedbackSystem()
        self.safety = SafetySystem()
        self.learning = LearningEngine()
        self.hardware_controller = HardwareController()

    def register_device(self, device_id, device_type, capabilities, connection):
        self.registry.register(device_id, device_type, capabilities, connection)

    def connect_device(self, device_id):
        device = self.registry.get(device_id)
        self.conn_manager.connect(device_id, device["connection"])

    def execute(self, device_id, command):
        device = self.registry.get(device_id)
        profile = self.registry.get_profile(device_id)

        interpreted = self.processor.interpret(command, device["capabilities"])

        if not self.safety.check(interpreted):
            return "Blocked by safety system"

        connection = self.conn_manager.get(device_id)

        self.executor.execute(connection, interpreted)

        feedback = self.feedback.receive(connection)

        self.learning.learn(profile, command)

        return {
            "interpreted": interpreted,
            "feedback": feedback,
            "suggestion": self.learning.suggest(profile)
        }