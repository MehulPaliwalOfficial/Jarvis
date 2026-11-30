from Features.HardwareRobotics.Connections.SerialConnection import SerialConnection
from Features.HardwareRobotics.Connections.BluetoothConnection import BluetoothConnection

# (WiFi optional for now)


class Executor:
    def __init__(self):
        self.connections = {}

    def get_connection(self, conn_type, address):
        key = f"{conn_type}:{address}"

        if key in self.connections:
            return self.connections[key]

        if conn_type == "serial":
            conn = SerialConnection(address)

        elif conn_type == "bluetooth":
            conn = BluetoothConnection(address)

        else:
            return None

        self.connections[key] = conn
        return conn

    def run(self, device, action):
        conn = self.get_connection(device["connection"], device["address"])

        if not conn:
            return "❌ Connection type not supported"

        try:
            conn.send(action)
            return f"✅ Executed '{action}' on {device['name']}"
        except Exception as e:
            return f"❌ Error: {str(e)}"
        

    