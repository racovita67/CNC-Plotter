# Arduino prototype

The first version of the plotter controller. It runs on an Arduino and talks to the PC over USB serial at 115200 baud (`usbcom.cpp`). The motion code (speed profiles, XY coordination, shift-register outputs) was later ported to C for the PIC18F27Q10 in `../PIC18F27Q10_CNC.X`.

The PC side is `../python_cnc`. The GUI there now talks to the PIC18 version over Bluetooth (`HC05Comm.py`). The original USB version of the GUI is kept in the git history under the tag `arduino-prototype`.
