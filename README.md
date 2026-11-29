# CNC PCB Plotter (PIC18F27Q10)

A three-axis CNC plotter that draws printed-circuit-board layouts with a pen. A Python GUI loads a Gerber file, converts it to G-code and sends it over Bluetooth to a PIC18F27Q10 microcontroller, which drives the stepper motors.

This is my bachelor's project (Gheorghe Asachi Technical University of Iași, Electronics, 2023). The thesis *Mașină-unealtă cu comandă numerică pentru trasarea cablajelor imprimate (CNC)* is written in Romanian.

<p align="center">
  <img src="docs/images/plotter.jpg" alt="The CNC plotter with a pen mounted on the Z axis" width="500">
</p>

## How it works

```
Gerber file -> Python GUI (Gerber to G-code) -> Bluetooth (HC-05, UART) -> PIC18F27Q10 -> A4988 drivers -> stepper motors
```

1. The GUI parses the top-layer Gerber file with regular expressions (`D01` becomes a drawing move `G01`, `D02` a travel move `G00`) and shows the traces.
2. On **Run** it sends the G-code line by line and waits for an acknowledgement from the microcontroller after each command.
3. The PIC18 parses `G00` (pen up, move), `G01` (pen down, draw) and `M30` (pen up, return to origin), and moves the axes.
4. Endstops and proximity sensors stop an axis through an interrupt; the firmware backs off and reports the event to the GUI.

## Firmware (C, MPLAB X + XC8)

Project folder: `PIC18F27Q10_CNC.X`

| File | Purpose |
|------|---------|
| `newmain.c` | Configuration bits, peripheral setup (Timer0, EUSART1, interrupt-on-change), command loop and G-code handling |
| `AccStep.c/h` | One stepper motor: position, direction and real-time speed profile (start speed, acceleration, maximum speed, stop speed) |
| `MultipleAccStep.c/h` | The XY axes together: mm to steps, microstepping, coordinated moves, Z up/down, limit-switch recovery |
| `serialcom.c/h` | Message framing and string parsing over UART |
| `srioexp.c/h` | Output expansion with an 74HC595 shift register (direction, microstepping and sleep pins) |
| `utilp18.c/h` | Pin configuration helpers |

Notes:

* **Clock:** 16 MHz crystal with the PLL, 64 MHz system clock. A 20 MHz crystal without the PLL was too slow to generate the step pulses at the required intervals.
* **Speed profiles:** based on Dave Austin's *Generate stepper-motor speed profiles in real time*, with an added equation so that a motor can start and stop at a chosen speed. The motors lose torque at low speed and skipped steps otherwise.
* **Drivers:** A4988 with selectable microstepping (up to 8).
* **UART:** interrupt-driven receive into a line buffer; the main loop parses complete lines.
* **History:** the first prototype ran on an Arduino (`ArduinoCNC/`). The motion code was then ported to bare-metal C on the PIC18.

## PC software (Python)

Folder: `python_cnc`

| File | Purpose |
|------|---------|
| `main.py` | Entry point; model, view and controller (MVC) |
| `GUI.py` | User interface (customtkinter) |
| `GerberReader.py` | Gerber to G-code conversion |
| `HC05Comm.py` | Serial (Bluetooth SPP) communication with acknowledgements |
| `CommonEmiter-F_Cu.gbr`, `g_code.txt` | Sample: layout of a common-emitter amplifier and its G-code |
| `PythonCom.py` | Serial communication used by the Arduino prototype |

```bash
pip install -r python_cnc/requirements.txt
cd python_cnc
python main.py
```

The serial port is set in `main.py` (`HC05SerialCom('COM6', 9600, ...)`): change `COM6` to the port of your HC-05 module.

## Limitations

* Only horizontal, vertical and diagonal lines are drawn, with a diagonal slope between 3.57° and 86.42°.
* Pad flashes (`D03`) and arcs (`G02`, `G03`) in the Gerber file are not drawn.
* The Z axis has two positions (pen up, pen down) and no limit sensor.
* There is no homing: the origin is set by hand before drawing.
* The machine draws with a pen. Adding a milling bit is a possible extension.

## Repository layout

```
PIC18F27Q10_CNC.X/   PIC18 firmware (MPLAB X project)
python_cnc/          PC software
ArduinoCNC/          First Arduino prototype
docs/images/         Photos
```
