"""

Send and read messages to and from Arduino through serial usb.

"""
import time
import serial
from threading import Thread
import re


class ArduinoSerialCom:
    def __init__(self, port: str, baudrate: int):
        self.HEADER_LENGTH = 2
        self.port = port
        self.is_connected = False
        self.baudrate = baudrate
        self.arduino = None
        self.recv_msg = ""  # Last received message.
        self.byte_stream = bytearray()
        self.recv_len = 1
        self.full_message_recv = False

        # regular expression
        self.p_firstchar = re.compile(r'[ 0-9]')
        self.p_header = re.compile(r'([1-9][0-9])|( |0[1-9])')  # Header regex

    def recv(self):
        """
        Function is made to be run within a thread. Takes in all the bytes received through serial. If the message
        is valid one, store it, if not don't even look at it.
        """
        while True:
            incoming_byte = self.arduino.read(1)

            list_to_ignore = [b'\x01', b'\x03', b'\x06', b'\x10', b'\x11', b'\x12', b'\x13', b'\x14']

            if incoming_byte in list_to_ignore:  # End-of-Text Received. Ignore it.
                print("Received byte is not alphanumeric.")
            else:
                try:
                    self.byte_stream.append(ord(incoming_byte))
                    if len(self.byte_stream) == 1:
                        match = self.p_firstchar.match(self.byte_stream.decode('utf-8'))  # See if first char is valid.
                        if not match:  # If not, delete the character just received.
                            self.byte_stream = bytearray()
                    elif len(self.byte_stream) == self.HEADER_LENGTH:
                        match = self.p_header.match(self.byte_stream.decode('utf-8'))  # Check if header is valid.
                        if match:
                            self.recv_len = int(self.byte_stream)  # If it is, prepare to take message.
                    elif len(self.byte_stream) == self.HEADER_LENGTH + self.recv_len:
                        self.recv_msg = self.byte_stream[self.HEADER_LENGTH:].decode('utf-8')
                        self.byte_stream = bytearray()
                        print(self.recv_msg)
                        self.full_message_recv = True
                except UnicodeDecodeError:
                    # Cand se includ functiile de stepper motor, pentru un motiv sau altul se trimit gunoaie pe serial...
                    self.byte_stream.pop()

    def _start_receive_thread(self):
        Thread(target=self.recv, daemon=True).start()

    def connect(self):
        try:
            self.arduino = serial.Serial(port=self.port, baudrate=self.baudrate)
            self._start_receive_thread()
            self.is_connected = True
        except serial.serialutil.SerialException:
             print("Unable to connect to Arduino.")
             self.is_connected = False

    def _process_message(self, msg: str):
        header = str(len(msg))
        full_msg = f'{header:>{self.HEADER_LENGTH}}' + msg
        return full_msg

    def send_message(self, msg):
        """
        Send a message through serial to Arduino. The other side must be receiving.
        They must be checking for Serial.available().
        """
        msg = self._process_message(msg)
        try:
            self.arduino.write(bytes(msg, 'utf-8'))
        except serial.serialutil.SerialException:
            self.is_connected = False
        time.sleep(0.05)
