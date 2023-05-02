# Importing Libraries
import time
import PythonCom
import GerberReader
import GUI
from threading import Thread

# Init Gerber Command extractor and Gerber Parser to G Code
gerber_pathlist = ["C:\_DiskD\_RMPj\KiCad\CommonEmiter\CommonEmiter-F_Cu.gbr"]
gerber_path = gerber_pathlist[0]


if __name__ == "__main__":
    app = GUI.App()
    app.mainloop()

# # Start a thread only to get input from keyboard without blocking main thread.
# key = False
# def get_input_thread():
#     global key
#     while True:
#         input('(!) ENTER A KEY TO START/PAUSE PROGRAM (!)\n')
#         if key is True:
#             key = False
#         else:
#             key = True
# Thread(target=get_input_thread, daemon=True).start()
#
# # Init Arduino Communication
# ard = PythonCom.ArduinoSerialCom('COM3', 115200)
# ard.connect()
#
# f = open(gcode_path, "r")
# time.sleep(0.1)
# ard.send_message("START")
#
# while True:
#     time.sleep(0.1)
#     if key:
#         gblock = f.readline().strip('\n')
#         if ard.is_connected is True and gblock:
#             print("Sent message:", gblock)
#             ard.send_message(gblock)
#             ti = 0
#             while ard.full_message_recv is False:
#                 ti += 1
#                 time.sleep(0.1)
#                 if ti > 20:
#                     break
#             if ard.full_message_recv is True:
#                 if ard.recv_msg != gblock:
#                     print("MESSAGE WAS RECEIVED WRONGLY. RECVMSG!=SENTMSG")
#                 ard.full_message_recv = False

