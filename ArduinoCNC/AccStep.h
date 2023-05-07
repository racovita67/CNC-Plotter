#ifndef AccStep_h
#define AccStep_h

#include "stdint.h"
#include "srioexp.h"
#include "Arduino.h"

#define DIRECTION_CW HIGH
#define DIRECTION_CCW LOW
#define SHIFTREG_DIRPINS 1  // 1 means you control direction pins through a shift register. 0 if not.

#define NOT_AT_LIMIT 0
#define LIMIT_REACHED 1

struct StepperMotor
{
    double alpha;
    double acceleration;
    double max_speed;
    double c_0;
    int32_t n_i;
    uint32_t ft;
    double c_n; //or c_n
    double delta_t;
    double speed;
    double c_min;
    int32_t target_pos;
    int32_t current_pos;
    double lastStepTime;
    const int *dirPin;
    const int *stepPin;
    uint32_t minPulseWidth;
    bool direction;
    volatile uint8_t interrupt_limit; // Make this variable true from interrupts only.

    // Newest implementations
    double start_speed;
    double stop_speed;
};


void initStepperMotor(struct StepperMotor *sm, double alpha, const int *dirPin, const int *stepPin);
/*
Set the target position for the stepper to reach. Target position is in steps to be made.
*/

void setTargetPositon(struct StepperMotor *sm, uint32_t target_pos);

long distanceToGo(struct StepperMotor *sm);

/*
Set the value of ω'. Compute c_0 because it's a function only of ω'.
*/
void setAcceleration(struct StepperMotor *sm, double acceleration);


/*
Set the value for ω_max. Compute c_min as its value is dependent only on the maximum speed.
*/
void setMaxSpeed(struct StepperMotor *sm, double max_speed);

void computeCurrentSpeed(struct StepperMotor *sm);

void stepSignal(struct StepperMotor *sm);

/*
Knowing the lastStepTime and delta_t we can make steps. Moving each step means current position increases.
*/
bool step(struct StepperMotor *sm);

/*Make steps until the target pos equals with the current position*/
void run(struct StepperMotor *sm);

void setStartSpeed(struct StepperMotor *sm, double start_speed);

void setStopSpeed(struct StepperMotor *sm, double stop_speed);

double getAcceleration(struct StepperMotor *sm);

double getMaxSpeed(struct StepperMotor *sm);

int32_t getCurrentPosition(struct StepperMotor *sm);

/*
    Stop the stepper at the current position. No more movement allowed.
*/
void emergencyStop(struct StepperMotor *sm);

#endif