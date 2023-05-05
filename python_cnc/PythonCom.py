"""

Send and read messages to and from Arduino through serial usb.

"""
import time
import serial
from threading import Thread
import re
from time import sleep
import os


class ObjectHoldingTheValue:
    """
    Makes it possible to call functions on variable change.
    """
    def __init__(self, initial_value):
        self._value = initial_value
        self._callbacks = []

    @property
    def value(self):
        return self._value

    @value.setter
    def value(self, new_value):
        old_value = self._value
        self._value = new_value
        self._notify_observers(old_value, new_value)

    def _notify_observers(self, old_value, new_value):
        for callback in self._callbacks:
            callback(old_value, new_value)

    def register_callback(self, callback):
        self._callbacks.append(callback)


class ArduinoSerialCom:
    def __init__(self, port: str, baudrate: int):
        self.HEADER_LENGTH = 2
        self.port = port
        self.is_connected = ObjectHoldingTheValue(initial_value=False)
        self.baudrate = baudrate
        self.arduino = None
        self.recv_msg = ""  # Last received message.
        self.byte_stream = bytearray()
        self.recv_len = 1
        self.full_message_recv = False
        self.i_timeout = 0
        self.sleepval = 0.1
        self.time_threshold = 2  # The timeout in seconds.
        self.file = None
        self.file_handle_pos = 0
        self.block = ObjectHoldingTheValue(initial_value='')

        # regular expression
        self.p_firstchar = re.compile(r'[ 0-9]')
        self.p_header = re.compile(r'([1-9][0-9])|( |0[1-9])')  # Header regex

    def recv(self):
        """
        Function is made to be run within a thread. Takes in all the bytes received through serial. If the message
        is valid one, store it, if not don't even look at it.
        """
        while True:
            try:
                incoming_byte = self.arduino.read(1)
            except serial.serialutil.SerialException:
                # Exception is sometimes risen when arduino is disconnected from USB port.
                break  # Close the thread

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
                    # Cand se includ functiile de stepper motor, pentru un motiv sau altul se trimit gunoaie pe serial
                    self.byte_stream.pop()
                except TypeError as e:
                    # Exception is sometimes risen when arduino is disconnected from USB port.
                    self.is_connected.value = False
                    print(e)

    def _start_receive_thread(self):
        Thread(target=self.recv, daemon=True).start()

    def connect(self):
        """
        For some reason the first message sent is never received by Arduino thus always send something when connecting
        """
        if self.is_connected.value is False:
            try:
                self.arduino = serial.Serial(port=self.port, baudrate=self.baudrate)
                self.is_connected.value = True
                self._start_receive_thread()
                self._send_start_message("START")
            except serial.serialutil.SerialException:
                print("Unable to connect to Arduino.")
                self.is_connected.value = False

    def _process_message(self, msg: str):
        header = str(len(msg))
        full_msg = f'{header:>{self.HEADER_LENGTH}}' + msg
        return full_msg

    def send_message(self, msg):
        """
        Send a message through serial to Arduino. The other side must be receiving.
        They must be checking for Serial.available().
        """
        if self.is_connected.value:
            msg = self._process_message(msg)
            try:
                self.arduino.write(bytes(msg, 'utf-8'))
            except serial.serialutil.SerialException:
                self.is_connected.value = False
            time.sleep(0.05)

    def _send_start_message(self, msg):
        self.send_message(msg)
        if self.is_connected.value:
            while self.full_message_recv is False and self.is_connected.value is True:
                self.i_timeout += 1
                sleep(self.sleepval)
                if self.i_timeout >= self.time_threshold / self.sleepval:
                    if len(self.byte_stream) == 0:  # Still testing condition
                        self.send_message(msg)  # If no bytes were received, resend message.
                    self.i_timeout = 0
            else:
                self.full_message_recv = False  # Reset flag signaling that we've used the received message.
                if self.recv_msg != msg:
                    print("(!): THE ACKNOWLEDGEMENT RECEIVED IS NOT VALID")
                    print(f"RECV: {self.recv_msg}, SENT: {msg}")

    def send_message_ack(self, msg):
        """
        Sends a message until you receive an acknowledgement from arduino or until arduino disconnects.
        """
        self.send_message(msg)
        if self.is_connected.value:
            while self.full_message_recv is False and self.is_connected.value is True:
                sleep(self.sleepval)
            else:
                self.full_message_recv = False  # Reset flag signaling that we've used the received message.
                if self.recv_msg != msg:
                    print("(!): THE ACKNOWLEDGEMENT RECEIVED IS NOT VALID")
                    print(f"RECV: {self.recv_msg}, SENT: {msg}")

    def open_file(self, filename):
        self.file = self.file = open(filename, 'r', encoding='utf-8')

    def send_fileline(self):
        """
            Check if file is already open. If it is, just send next line out of it. If not, open it and read first
            line out of it.
            Returns True if line was send succesfully and False if there's nothing else to send
        """
        if self.file and self.is_connected.value:
            self.block.value = self.file.readline()
            if len(self.block.value) == 1:  # Ignore if you find only '\n'.
                self.block.value = self.file.readline()
            if self.block.value == '':
                self.file.close()
                self.file = None
                self.file_handle_pos = 0
            else:
                if os.name == 'nt':  # Windows uses \r\n thus need to add +1 at file_handle_pos.
                    self.file_handle_pos += len(self.block.value) + 1
                else:
                    raise OSError("File handling is implemented only on Windows.")
                self.send_message_ack(self.block.value[:-1])

    def get_filehandler(self):
        return self.file_handle_pos

    def get_last_fileline(self):
        return self.block.value

