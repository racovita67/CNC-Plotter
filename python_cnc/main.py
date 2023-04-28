# Importing Libraries
import time
import PythonCom
import GerberReader
from threading import Thread

# Init Gerber Command extractor and Gerber Parser to G Code
gerber_pathlist = ["C:\_DiskD\_RMPj\CNC_Plotter\Circuite\S\hello\pcb\hello-F_Cu.gbr",
                   "C:\_DiskD\_RMPj\CNC_Plotter\Circuite\gerber\Drawing-F_Cu.gbr",
                   "C:\_DiskD\_RMPj\CNC_Plotter\Circuite\AmplificatorInversor\pcb\AmplificatorInversor-F_Cu.gbr",
                   "C:\_DiskD\_RMPj\CNC_Plotter\Circuite\CommonEmiter\CommonEmiter-F_Cu.gbr"]
gerber_path = gerber_pathlist[3]
gerber_cmd = ""
gCE = GerberReader.GerberCommandExtractor()
gSP = GerberReader.GerberSyntaxParser()

gcode_path = "g_code.txt"  # Init gcode file path

gSP.create_gcode_file(gcode_path)  # Gerber Parser + G Code file
gSP.init_gcode_file()

gCE.open_gerber_file(gerber_path)
while gerber_cmd != 'EOF':
    gerber_cmd = gCE.get_command()
    if gerber_cmd != 'EOF':
        block = gSP.syntax_parser(gerber_cmd)
        if block:
            gSP.write_gcode_block(block)
gSP.close_gcode_file()  # Gerber successfully parsed into G Code.


# Start a thread only to get input from keyboard without blocking main thread.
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

# Init Arduino Communication
ard = PythonCom.ArduinoSerialCom('COM3', 115200)
ard.connect()

f = open(gcode_path, "r")
time.sleep(0.1)
ard.send_message("START")

while True:
    time.sleep(0.1)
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
                if ard.recv_msg != gblock:
                    pass # print("MESSAGE WAS RECEIVED WRONGLY. RECVMSG!=SENTMSG")
                ard.full_message_recv = False

