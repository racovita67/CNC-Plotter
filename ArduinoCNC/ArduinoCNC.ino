#include "usbcom.h"
#include "srioexp.h"
#include "AccStep.h"
#include "MultipleAccStep.h"
#include <string.h>

struct StepperMotor stp1;
struct StepperMotor stp2;
struct StepperMotor stpz;
struct CNC_Control_Steppers ccs;

const int stepPinx = 4;
const int stepPiny = 5;
const int stepPinz = 6;
const int dirPinx = SR_PIN_0;  // Must use sr_writestate instead of DigitalWrite Shift Register pins
const int dirPiny = SR_PIN_1;
const int dirPinz = SR_PIN_2;
const int xms1 = SR_PIN_3;
const int xms2 = SR_PIN_4;
const int yms1 = SR_PIN_5;
const int yms2 = SR_PIN_6;
const int sleepPin = SR_PIN_7;

const int serPin = 7;
const int srclkPin = 9;
const int oePin = 8;

const int interruptPinXAxis = 2;
const int interruptPinYAxis = 3;


struct message msg1;
uint8_t is_command = FALSE;
char str_3[4]; // First three characters out of a string.
char str_coordX[13];  //Worst case: -1234.123456 -> 12 + '\0' -> 13
char str_coordY[13];
double x_coord;
double y_coord;
char str_emX[10] = "EMX";
char str_emY[10] = "EMY";
int32_t empos;


void setup() {
    Serial.begin(115200);
    pinMode(interruptPinXAxis, INPUT);
    pinMode(interruptPinYAxis, INPUT);
    attachInterrupt(digitalPinToInterrupt(interruptPinXAxis), ISR_ContactDetection, CHANGE);
    attachInterrupt(digitalPinToInterrupt(interruptPinYAxis), ISR_ContactDetection, CHANGE);

    // Configure Shift Register used to expand output pins.
    sr_pinConfig(&serPin, &srclkPin, &oePin);
    sr_writestate(sleepPin, HIGH);
    
    // Init stepper motor 1's struct
    initStepperMotor(&stp1, 1.8, &dirPinx, &stepPinx);
    setAcceleration(&stp1, 2000*1.8/360*2*PI);  //3000 acc...
    setMaxSpeed(&stp1, 1000*1.8/360*2*PI);
    setStartSpeed(&stp1, 500*1.8/360*2*PI);
    setStopSpeed(&stp1, 500*1.8/360*2*PI);

    // Init stepper motor 2's struct
    initStepperMotor(&stp2, 1.8, &dirPiny, &stepPiny);
    setAcceleration(&stp2, 2000*1.8/360*2*PI);
    setMaxSpeed(&stp2, 1000*1.8/360*2*PI);
    setStartSpeed(&stp2, 500*1.8/360*2*PI);
    setStopSpeed(&stp2, 500*1.8/360*2*PI);

    // Init stepper motor 3's struct
    initStepperMotor(&stpz, 1.8, &dirPinz, &stepPinz);
    setAcceleration(&stpz, 2000*1.8/360*2*PI);
    setMaxSpeed(&stpz, 800*1.8/360*2*PI);
    setStartSpeed(&stpz, 500*1.8/360*2*PI);
    setStopSpeed(&stpz, 500*1.8/360*2*PI);

    // Init CNC
    init_CCS(&ccs, &stp1, &stp2, &stpz, &xms1, &xms2, &yms1, &yms2);

    // Init other variables.
    delay(500);
}
void loop() {
    if(Serial.available())  // Check if there's something to receive.
    {
        /*Serial available means there's at least one byte to receive. Delay so we know for sure whole message has been received into
        Serial available internal buffer.*/
        delay(50);
        read_message(&msg1);  // Receive a message through serial. (Serial.read()).
        Serial.println("----------------");
        is_command = TRUE;
    }
    if(is_command == TRUE)
    {
        is_command = FALSE;
        pcopy_string(msg1.body, str_3, 3);
        
        if(strcompare(str_3, "G00"))
        {   
            str_slice(msg1.body, str_coordX, str_find(msg1.body, 'X') + 1, str_find(msg1.body, 'Y') - 1);
            str_slice(msg1.body, str_coordY, str_find(msg1.body, 'Y') + 1, str_find(msg1.body, ';'));
            x_coord = strtod(str_coordX, NULL);
            y_coord = strtod(str_coordY, NULL);
            z_up(&ccs);
            run_mm(&ccs, x_coord, y_coord);
            send_message(msg1.body);

        }
        else if(strcompare(str_3, "G01"))
        {
            str_slice(msg1.body, str_coordX, str_find(msg1.body, 'X') + 1, str_find(msg1.body, 'Y') - 1);
            str_slice(msg1.body, str_coordY, str_find(msg1.body, 'Y') + 1, str_find(msg1.body, ';'));
            x_coord = strtod(str_coordX, NULL);
            y_coord = strtod(str_coordY, NULL);
            z_down(&ccs);
            run_mm(&ccs, x_coord, y_coord);
            send_message(msg1.body); 
        }
        else if(strcompare(str_3, "M30"))
        {
            z_up(&ccs);
            run_mm(&ccs, 0, 0);
            send_message(msg1.body);
        }
        else
        {
            send_message(msg1.body);
        }
    }
    if(stp1.interrupt_limit == LIMIT_REACHED)  // What to do when sensor detect that CNC reached it's limit
    {
        detachInterrupt(digitalPinToInterrupt(interruptPinXAxis));  // We've already got an interrupt for X axis, pause it a bit.
        // Serial.println("InterruptOnX");  // Testing purposes
        delay(500);  // Wait a bit, so that direction change won't happed instantaneously.
        empos = emergencyRun(&ccs);  // Take action for the detected emergency.
        ui8_tostr(str_emX+3, empos);
        send_message(str_emX);
        attachInterrupt(digitalPinToInterrupt(interruptPinXAxis), ISR_ContactDetection, CHANGE);  // Get ready for another interrupt from sensors.
    }
    if(stp2.interrupt_limit == LIMIT_REACHED)
    {
        detachInterrupt(digitalPinToInterrupt(interruptPinYAxis));
        // Serial.println("InterruptOnY");  // Testing purposes
        delay(500);
        empos = emergencyRun(&ccs);
        ui8_tostr(str_emY+3, empos);
        send_message(str_emY);
        attachInterrupt(digitalPinToInterrupt(interruptPinYAxis), ISR_ContactDetection, CHANGE);
    }
    

}

void ISR_ContactDetection() {
    if(digitalRead(interruptPinXAxis) == 0)  // Falling edge detection for mechanical commutator on X Axis
        stp1.interrupt_limit = LIMIT_REACHED;
    if(digitalRead(interruptPinYAxis) == 0)  // Falling edge detection for SN04 sensors on Y axis
        stp2.interrupt_limit = LIMIT_REACHED;
}