"""

(!) Within class ModelSerialCom, the port of HC05SerialCom must be set by hand :).
    Unfortunately setting the port isn't a part of the GUI, yet...

"""

import GUI
import HC05Comm
from time import sleep
from threading import Thread
import GerberReader

FILEPATH_GCODE = "g_code.txt"


class Observable:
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


class ModelCNC:
    """
        # self.coord = Observable({'x': 0.0, 'y': 0.0, 'z': 0.0}) doesn't work when you change the values for a certain
        key. self.coord.value['x'] won't determine the call of "_notify_observers". Only self.coord.value = other_dict
        does notify.

    """
    def __init__(self):
        self.DECIMAL_PLACES = 3
        self.Z_RISEN_VALUE = 20.000
        self.Z_FALLEN_VALUE = 0.0

        self.x = Observable(0.0)
        self.y = Observable(0.0)
        self.z = Observable(0.0)

    def x_modify(self, val):
        """
        Modify the current coordinates and returns a G-Code that does the job.
        """
        self.x.value = round(self.x.value - val, self.DECIMAL_PLACES)
        return f"G00 X{self.x.value} Y{self.y.value};"

    def y_modify(self, val):
        """
        Modify the current coordinates and returns a G-Code that does the job.
        """
        self.y.value = round(self.y.value + val, self.DECIMAL_PLACES)
        return f"G00 X{self.x.value} Y{self.y.value};"

    def z_rise(self):
        self.z.value = self.Z_RISEN_VALUE
        return f"G00 X{self.x.value} Y{self.y.value};"

    def z_fall(self):
        self.z.value = self.Z_FALLEN_VALUE
        return f"G01 X{self.x.value} Y{self.y.value};"

    def update_coordinates(self, x, y, z):
        if x != self.x.value:
            self.x.value = x
        if y != self.y.value:
            self.y.value = y
        if z != self.z.value:
            self.z.value = z


class ModelSerialCom(Thread):
    def __init__(self):
        super().__init__(daemon=True)
        self.con_status = Observable(False)
        self.gblock = Observable('')
        self.hc05 = HC05Comm.HC05SerialCom('COM6', 9600, stopbits=1, line_feed_msg=True)
        self.is_ft = False  # Is file transfer
        self.is_cmd = False
        self.cmd = ''
        self.is_recv_msg = Observable(False)

    def run(self):
        while True:
            sleep(0.1)  # Reduce CPU usage for this thread.
            if self.con_status.value is False:
                self.con_status.value = self.hc05.connect()  # Try connecting to arduino
            else:
                if self.is_ft is True:
                    self.hc05.send_fileline()
                    self.gblock.value = self.hc05.block[:-1]  # Ignore '\n'.
                if self.is_cmd is True:
                    self.hc05.send_message_ack(self.cmd)
                    self.is_cmd = False
                if self.hc05.full_message_recv is True:
                    self.is_recv_msg.value = True
                    self.hc05.full_message_recv = False  # Flag that we've done something with the received message :)

    def send_command(self, msg: str):
        if self.is_cmd is False:
            self.is_cmd = True
            self.cmd = msg

    def resume_ft(self):
        if self.is_ft is False:
            self.hc05.open_file(FILEPATH_GCODE)
            if self.hc05.file_handle_pos != 0:  # If file was previously opened
                self.hc05.restore_filehandle()
            self.is_ft = True

    def pause_ft(self):
        if self.is_ft is True:
            self.hc05.close_file(FILEPATH_GCODE)
            self.is_ft = False


class Controller:
    def __init__(self):
        self.model_ard = ModelSerialCom()
        self.model_ard.con_status.register_callback(self.ConnectionStatusChanged)
        self.model_ard.gblock.register_callback(self.CoordinatesChangedByRun)
        self.model_ard.gblock.register_callback(self.UpdateCurrentCoordinate)
        self.model_ard.is_recv_msg.register_callback(self.EmergencyUpdateCoordinates)
        self.model_cnc = ModelCNC()  # Create a CNC model to register the data from Arduino.
        self.model_cnc.x.register_callback(self.XChanged)
        self.model_cnc.y.register_callback(self.YChanged)
        self.model_cnc.z.register_callback(self.ZChanged)
        self.view = GUI.App()
        self.view.right_frame.autocmd_frame.run_button.configure(command=self.ResumeFileTransfer)
        self.view.right_frame.autocmd_frame.pause_button.configure(command=self.PauseFileTransfer)
        self.view.right_frame.mancmd_frame.vb1_frame.up_button.configure(command=self.x_increase)
        self.view.right_frame.mancmd_frame.vb1_frame.down_button.configure(command=self.x_decrease)
        self.view.right_frame.mancmd_frame.vb1_frame.right_button.configure(command=self.y_increase)
        self.view.right_frame.mancmd_frame.vb1_frame.left_button.configure(command=self.y_decrease)
        self.view.right_frame.mancmd_frame.vb1_frame.zup_button.configure(command=self.z_rise)
        self.view.right_frame.mancmd_frame.vb1_frame.zdown_button.configure(command=self.z_fall)
        self.view.left_frame.gerberloader_frame.loadgerber_button.configure(command=self.LoadGerber)

    def x_increase(self):
        if self.model_ard.is_cmd is False:
            movement_value = self.view.right_frame.mancmd_frame.get_move_value()
            gcode = self.model_cnc.x_modify(movement_value)
            self.view.middle_frame.displayCurrentCommand(gcode)
            self.model_ard.send_command(gcode)

    def x_decrease(self):
        if self.model_ard.is_cmd is False:
            movement_value = self.view.right_frame.mancmd_frame.get_move_value()
            gcode = self.model_cnc.x_modify(-movement_value)
            self.view.middle_frame.displayCurrentCommand(gcode)
            self.model_ard.send_command(gcode)

    def y_increase(self):
        if self.model_ard.is_cmd is False:
            movement_value = self.view.right_frame.mancmd_frame.get_move_value()
            gcode = self.model_cnc.y_modify(movement_value)
            self.view.middle_frame.displayCurrentCommand(gcode)
            self.model_ard.send_command(gcode)

    def y_decrease(self):
        if self.model_ard.is_cmd is False:
            movement_value = self.view.right_frame.mancmd_frame.get_move_value()
            gcode = self.model_cnc.y_modify(-movement_value)
            self.view.middle_frame.displayCurrentCommand(gcode)
            self.model_ard.send_command(gcode)

    def z_rise(self):
        if self.model_ard.is_cmd is False:
            gcode = self.model_cnc.z_rise()
            self.view.middle_frame.displayCurrentCommand(gcode)
            self.model_ard.send_command(gcode)

    def z_fall(self):
        if self.model_ard.is_cmd is False:
            gcode = self.model_cnc.z_fall()
            self.view.middle_frame.displayCurrentCommand(gcode)
            self.model_ard.send_command(gcode)

    def ResumeFileTransfer(self):
        self.model_ard.resume_ft()

    def PauseFileTransfer(self):
        self.model_ard.pause_ft()

    def ConnectionStatusChanged(self, old_value, new_value):
        self.view.right_frame.constatus_frame.set_con_status(old_value, new_value)

    def CoordinatesChangedByRun(self, old_value, new_value):
        cdict = dict()
        if new_value[0:3] == "G00" or new_value[0:3] == "G01":
            cdict['x'] = float(new_value[new_value.find("X") + 1: new_value.find("Y") - 1])
            cdict['y'] = float(new_value[new_value.find("Y") + 1: new_value.find(";")])
            if new_value[2] == "0":
                cdict['z'] = 0.0
            else:
                cdict['z'] = 20.000
            self.model_cnc.update_coordinates(cdict['x'], cdict['y'], cdict['z'])

    def UpdateCurrentCoordinate(self, old_value, new_value):
        self.view.middle_frame.displayCurrentCommand(new_value)

    def XChanged(self, old_value, new_value):
        self.view.left_frame.coordinate_frame_x.config_target_to_current()
        self.view.left_frame.coordinate_frame_x.update_target_pos(new_value)

    def YChanged(self, old_value, new_value):
        self.view.left_frame.coordinate_frame_y.config_target_to_current()
        self.view.left_frame.coordinate_frame_y.update_target_pos(new_value)

    def ZChanged(self, old_value, new_value):
        self.view.left_frame.coordinate_frame_z.config_target_to_current()
        self.view.left_frame.coordinate_frame_z.update_target_pos(new_value)

    def EmergencyUpdateCoordinates(self, old_value, new_value):
        if self.model_ard.hc05.recv_msg[0:3] == "EMX":
            new_coord_mm = (8 / (360/1.8)) * float(self.model_ard.hc05.recv_msg[3:])
            self.model_cnc.x.value = new_coord_mm
        if self.model_ard.hc05.recv_msg[0:3] == "EMY":
            new_coord_mm = (8 / (360/1.8)) * float(self.model_ard.hc05.recv_msg[3:])
            self.model_cnc.y.value = new_coord_mm

    def LoadGerber(self):
        """
        Empowers the controller a bit too much.
        """
        filename = self.view.load_gerber_file()

        if filename:
            self.view.left_frame.gerberloader_frame.scframe.copy_file_into_textbox(filename)
            gerber_cmd = ""
            gCE = GerberReader.GerberCommandExtractor()
            gSP = GerberReader.GerberSyntaxParser()

            gSP.create_gcode_file(FILEPATH_GCODE)  # Gerber Parser + G Code file
            gSP.init_gcode_file()

            gCE.open_gerber_file(filename)
            while gerber_cmd != 'EOF':
                gerber_cmd = gCE.get_command()
                if gerber_cmd != 'EOF':
                    block = gSP.syntax_parser(gerber_cmd)
                    if block:
                        gSP.write_gcode_block(block)
            gSP.close_gcode_file()  # Gerber successfully parsed into G Code.
            self.view.left_frame.gerberloader_frame.scframe2.copy_file_into_textbox(FILEPATH_GCODE)

            self.view.middle_frame.coordinate_canvas.clear_canvas()
            offset_x = 60
            offset_y = 60
            self.view.middle_frame.coordinate_canvas.place_origin(offset_x, offset_y)
            ccx = 0 + offset_x  # Current Coord X
            ccy = 0 + offset_y  # Current Coord Y
            file = open(FILEPATH_GCODE, 'r', encoding='utf-8')
            block = file.readline()
            while block != '':
                if len(block) > 2:
                    if block[0:3] == "G00":
                        ccx = float(block[block.find("X") + 1: block.find("Y") - 1]) + offset_x
                        ccy = float(block[block.find("Y") + 1: block.find(";")]) + offset_y
                    if block[0:3] == "G01":
                        new_ccx = float(block[block.find("X") + 1: block.find("Y") - 1]) + offset_x
                        new_ccy = float(block[block.find("Y") + 1: block.find(";")]) + offset_y
                        self.view.middle_frame.coordinate_canvas.cartesiansys_create_line(ccx, ccy, new_ccx, new_ccy)
                        ccx = new_ccx
                        ccy = new_ccy
                block = file.readline()
            file.close()


if __name__ == "__main__":
    c = Controller()
    c.model_ard.start()
    c.view.mainloop()
