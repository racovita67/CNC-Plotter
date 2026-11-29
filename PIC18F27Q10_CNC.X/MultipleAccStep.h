#ifndef MultipleAccStep_H
#define MultipleAccStep_H

#include "AccStep.h"
#include "utilp18.h"

#ifndef TRUE
#define TRUE 1
#endif

#ifndef FALSE
#define FALSE 0
#endif

#define REPOSITION_SAFEMODE TRUE

#define STEPPER_N 2 // 2 steppers make up XY Plane. Constant not meant to be changed ever.
#define MILIMETERS_PER_REV 8  // Lead of the thread used in CNC.
#define MAX_CONSTANT_SPEED 900*1.8/360*2*PI  // Used in run_constant_speed()
#define MAX_MS 8 // Maximum microstepping value.

#ifndef SHIFTREG_MSPINS
#define SHIFTREG_MSPINS 1
#endif

struct CNC_Control_Steppers
{
    struct StepperMotor *smv[STEPPER_N]; // X axis stepper is smv[0], Y axis stepper is smv[1]
    struct StepperMotor *smz;  // Z stepper

    uint8_t emergencyMM; // Amount of mm to go in the opposite direction in case limit was reached.

    /*A4988 Stepper Driver Parameters*/
    uint8_t x_microstepping; //Microstepping factor. From 1 to MAX_MS.
    uint8_t y_microstepping;
    const int *xms1;
    const int *xms2;
    const int *yms1;
    const int *yms2;

    //Physical parameters of the CNC Machine
    double mm_per_step;  //Milimeters per step.
};


void init_CCS(struct CNC_Control_Steppers *ccs, struct StepperMotor *smx, struct StepperMotor *smy, struct StepperMotor *smz,
        const uint8_t xms1, const uint8_t xms2, const uint8_t yms1, const uint8_t yms2);

uint8_t get_x_ms(struct CNC_Control_Steppers *ccs);
uint8_t get_y_ms(struct CNC_Control_Steppers *ccs);

void set_x_microstepping(struct CNC_Control_Steppers *ccs, uint8_t microstep);
void set_y_microstepping(struct CNC_Control_Steppers *ccs, uint8_t microstep);
 
/*
    (!) ALLOWED SLOPE INTERVAL IS ( atan(1/(MAX_MS * 2)) , atan(MAX_MS * 2) ) = (3.57°, 86.42°).
    Analysis of most favorable case. y microstepping = 1. y_target = 400, how low can x_target get?
    400/16 = 25 (Can't microstep further down and x speed is at MIN_SPEED = MAX_SPEED/2)
*/
void run_constant_speed(struct CNC_Control_Steppers *ccs);

/*
    Set current coordinates of the cnc in mm.
    Slopes must fulfill "run_constant_speed" requirements.
*/
void run_mm(struct CNC_Control_Steppers *ccs, double x_target, double y_target);

void z_down(struct CNC_Control_Steppers *ccs);

void z_up(struct CNC_Control_Steppers *ccs);

/* NONFUNCTIONAL FUNCTION. DO NOT USE
Start & Stop Speeds must be 0.
WARNING: Arduino might not have enough processing power for this function.
*/
void run_slope(struct CNC_Control_Steppers *ccs);

/* NONFUNCTIONAL FUNCTION. DO NOT USE.
*/
void run_sync(struct CNC_Control_Steppers *ccs);

/*
    Move away from the CNC extremities. Should be called only when interrupt_limit == LIMIT_REACHED
*/
int32_t emergencyRun(struct CNC_Control_Steppers *ccs);

int32_t mmToSteps(struct CNC_Control_Steppers *ccs, double mm);

double stepsToMM(struct CNC_Control_Steppers *ccs, double steps);

#endif