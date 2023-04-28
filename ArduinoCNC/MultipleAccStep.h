#ifndef MultipleAccStep_H
#define MultipleAccStep_H

#include "AccStep.h"

#ifndef TRUE
#define TRUE 1
#endif

#ifndef FALSE
#define FALSE 0
#endif

#define REPOSITION_SAFEMODE TRUE

#define MILIMETERS_PER_REV 8  // Lead of the thread used in CNC.
#define STEPPER_N 2 //Number of stepper motors. Always 2.
#define MAX_CONSTANT_SPEED 900*1.8/360*2*PI  // Used in run_constant_speed()
#define MAX_MS 8

struct CNC_Control_Steppers
{
    struct StepperMotor *smv[STEPPER_N];
    struct StepperMotor *smz;
    uint8_t x_microstepping; //Microstepping factor. From 1 to 16 max.
    uint8_t y_microstepping;
    const int *xms1;
    const int *xms2;
    const int *yms1;
    const int *yms2;
    double mm_per_step;  //Milimeters per step.
};


void init_CCS(struct CNC_Control_Steppers *ccs, struct StepperMotor *sm1, struct StepperMotor *sm2, struct StepperMotor *smz, const int *xms1, const int *xms2, const int *yms1, const int *yms2);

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
Start & Stop Speeds must be 0.
WARNING: Arduino might not have enough processing power for this function.
*/
void run_slope(struct CNC_Control_Steppers *ccs);


void run_sync(struct CNC_Control_Steppers *ccs);


//Currently working on...
void run_mm(struct CNC_Control_Steppers *ccs, double x_target, double y_target);

void z_down(struct CNC_Control_Steppers *ccs);

void z_up(struct CNC_Control_Steppers *ccs);



#endif