# Importing Libraries
from time import sleep
import PythonCom
import GUI
from threading import Thread
from functools import partial
gcode_path = "g_code.txt"


class ArduinoComThread(Thread):
    def __init__(self, daemon=True):
        super().__init__(daemon=daemon)
        self.ard = PythonCom.ArduinoSerialCom('COM3', 115200)
        self.filename = gcode_path
        self.is_filetransfer = False
        self.ft_observers = list()
        self.ft_observers_arg = dict()

        # Coordinates values
        self.cdict = {'x': 0.0, 'y': 0.0, 'z': 0.0}
        self.dict_move = dict()
        self.move_val = 1

    def resume_file_transfer(self):
        filehandle = self.ard.get_filehandler()
        self.ard.open_file(self.filename)
        if filehandle != 0:
            self.ard.file.seek(filehandle)
        self.is_filetransfer = True

    def pause_file_transfer(self):
        self.is_filetransfer = False
        if self.ard.file is not None:
            self.ard.file.close()

    def xup(self):
        if self.ard.is_connected.value is True and self.is_filetransfer is False:
            if self.ard.i_timeout == 0:
                block = f"G00 X{round(self.cdict['x']-self.move_val, 3)} Y{self.cdict['y']};\n"
                self.ard.block.value = block
                self.save_x_y_z_data(None, block)
                self.ard.send_message_ack(block)

    def xdown(self):
        if self.ard.is_connected.value is True and self.is_filetransfer is False:
            if self.ard.i_timeout == 0:
                block = f"G00 X{round(self.cdict['x']+self.move_val, 3)} Y{self.cdict['y']};\n"
                self.ard.block.value = block
                self.save_x_y_z_data(None, block)
                self.ard.send_message_ack(block)

    def yleft(self):
        if self.ard.is_connected.value is True and self.is_filetransfer is False:
            if self.ard.i_timeout == 0:
                block = f"G00 X{self.cdict['x']} Y{round(self.cdict['y']-self.move_val, 3)};\n"
                self.ard.block.value = block
                self.save_x_y_z_data(None, block)
                self.ard.send_message_ack(block)

    def yright(self):
        if self.ard.is_connected.value is True and self.is_filetransfer is False:
            if self.ard.i_timeout == 0:
                block = f"G00 X{self.cdict['x']} Y{round(self.cdict['y']+self.move_val, 3)};\n"
                self.ard.block.value = block
                self.save_x_y_z_data(None, block)
                self.ard.send_message_ack(block)

    def zup(self):
        if self.ard.is_connected.value is True and self.is_filetransfer is False:
            if self.ard.i_timeout == 0:
                if self.cdict['z'] > 0:
                    block = f"G00 X{self.cdict['x']} Y{self.cdict['y']};\n"
                    self.ard.block.value = block
                    self.save_x_y_z_data(None, block)
                    self.ard.send_message_ack(block)

    def zdown(self):
        if self.ard.is_connected.value is True and self.is_filetransfer is False:
            if self.ard.i_timeout == 0:
                if self.cdict['z'] == 0:
                    block = f"G01 X{self.cdict['x']} Y{self.cdict['y']};\n"
                    self.ard.block.value = block
                    self.save_x_y_z_data(None, block)
                    self.ard.send_message_ack(block)

    def set_move_val(self, value, event):
        """
        Used within tkinter events
        """
        self.move_val = self.dict_move[value.get_move_value()]

    def save_x_y_z_data(self, old_val, new_val):
        """
        Method is a callback of ObjectHoldingTheValue object.
        """
        print(new_val)
        if new_val[0:3] == "G00" or new_val[0:3] == "G01":
            self.cdict['x'] = float(new_val[new_val.find("X") + 1: new_val.find("Y") - 1])
            self.cdict['y'] = float(new_val[new_val.find("Y") + 1: new_val.find(";")])
            if new_val[2] == "0":
                self.cdict['z'] = 0.0
            else:
                self.cdict['z'] = 20.000

    def run(self):
        while True:
            sleep(1)
            print("Arduino Com:")
            self.ard.connect()
            if self.is_filetransfer:
                self.ard.send_fileline()
                if self.ard.block == '':
                    self.is_filetransfer = False


if __name__ == "__main__":
    # Start Arduino communication thread
    ArduinoThread = ArduinoComThread(daemon=True)
    ArduinoThread.start()

    # Start GUI.
    app = GUI.App()
    # Configure GUI commands:
    app.right_frame.autocmd_frame.run_button.configure(command=ArduinoThread.resume_file_transfer)
    app.right_frame.autocmd_frame.pause_button.configure(command=ArduinoThread.pause_file_transfer)
    app.right_frame.mancmd_frame.vb1_frame.up_button.configure(command=ArduinoThread.xup)
    app.right_frame.mancmd_frame.vb1_frame.down_button.configure(command=ArduinoThread.xdown)
    app.right_frame.mancmd_frame.vb1_frame.left_button.configure(command=ArduinoThread.yleft)
    app.right_frame.mancmd_frame.vb1_frame.right_button.configure(command=ArduinoThread.yright)
    app.right_frame.mancmd_frame.vb1_frame.zup_button.configure(command=ArduinoThread.zup)
    app.right_frame.mancmd_frame.vb1_frame.zdown_button.configure(command=ArduinoThread.zdown)


    ArduinoThread.dict_move = app.right_frame.mancmd_frame.dict_moveval
    app.right_frame.mancmd_frame.slider_1.bind("<ButtonRelease-1>", partial(ArduinoThread.set_move_val,
                                                                            app.right_frame.mancmd_frame))
    # Configure callbacks for ArduinoCom
    ArduinoThread.ard.is_connected.register_callback(app.right_frame.constatus_frame.show_is_connected)
    ArduinoThread.ard.block.register_callback(app.middle_frame.change_label_end)
    ArduinoThread.ard.block.register_callback(app.left_frame.coordinate_frame_x.x_update_pos)
    ArduinoThread.ard.block.register_callback(app.left_frame.coordinate_frame_y.y_update_pos)
    ArduinoThread.ard.block.register_callback(app.left_frame.coordinate_frame_z.z_update_pos)
    ArduinoThread.ard.block.register_callback(ArduinoThread.save_x_y_z_data)
    app.mainloop()
