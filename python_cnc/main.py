# Importing Libraries
import time
import PythonCom
import gerber_reader
from threading import Thread

# Init Gerber Command extractor and Gerber Parser to G Code
gerber_path = "C:\_DiskD\_RMPj\CNC_Plotter\Circuite\S\hello\pcb\hello-F_Cu.gbr"
#gerber_path = "C:\_DiskD\_RMPj\CNC_Plotter\Circuite\gerber\Drawing-F_Cu.gbr"
#gerber_path = "C:\_DiskD\_RMPj\CNC_Plotter\Circuite\AmplificatorInversor\pcb\AmplificatorInversor-F_Cu.gbr"
gerber_cmd = ""
gerber_ce = gerber_reader.GerberCommandExtractor()
gerber_sp = gerber_reader.GerberSyntaxParser()

# Init gcode file path
gcode_path = "g_code.txt"

# Init Arduino Communication
ard = PythonCom.ArduinoSerialCom('COM3', 115200)
ard.connect()

# Gerber Parser + G Code file
gerber_sp.create_gcode_file(gcode_path)
gerber_sp.init_gcode_file()

gerber_ce.open_gerber_file(gerber_path)
while gerber_cmd != 'EOF':
    gerber_cmd = gerber_ce.get_command()
    if gerber_cmd != 'EOF':
        block = gerber_sp.syntax_parser(gerber_cmd)
        if block:
            gerber_sp.write_gcode_block(block)
gerber_ce.close_gerber_file()
gerber_sp.close_gcode_file()


key = False
def get_input_thread():
    global key
    while True:
        input('(!) ENTER A KEY TO START/PAUSE PROGRAM (!)')
        if key is True:
            key = False
        else:
            key = True
Thread(target=get_input_thread, daemon=True).start()


f = open(gcode_path, "r")
time.sleep(0.1)
ard.send_message("START")

while True:
    # time.sleep(1.5)
    if key:
        gblock = f.readline().strip('\n')
        if ard.is_connected is True and gblock:
            print("Sent message:", gblock)
            ard.send_message(gblock)
            ti = 0
            while ard.full_message_recv is False:
                ti += 1
                time.sleep(0.1)
                if ti > 20:
                    break
            if ard.full_message_recv is True:
                ard.full_message_recv = False

