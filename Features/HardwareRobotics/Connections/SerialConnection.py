import serial
import time


class SerialConnection:
    def __init__(self, port, baudrate=9600):
        self.port = port
        self.baudrate = baudrate
        self.connection = None
        self.connect()

    def connect(self):
        self.connection = serial.Serial(self.port, self.baudrate, timeout=1)
        time.sleep(2)

    def send(self, data):
        if not self.connection:
            self.connect()

        message = (data + "\n").encode()
        self.connection.write(message)