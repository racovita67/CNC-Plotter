#include "AccStep.h"
#include <stdio.h>
#include "serialcom.h"

/*
 * Note: Script was first made in Arduino then converted to work with
 * PIC18F27Q10.
 */

void initStepperMotor(struct StepperMotor *sm, double alpha, volatile uint8_t *trisaddr, volatile uint8_t *lataddr,
         uint8_t dirPin,  uint8_t stepPin)
{
    sm->alpha = alpha/360*2*PI;
    sm->acceleration = 1;
    sm->max_speed = 1;
    sm->c_0 = 0;
    sm->n_i = 0;
    sm->ft = 1E6;
    sm->c_n = 0;
    sm->delta_t = 0;
    sm->speed = 0;
    sm->c_min = 0;
    sm->target_pos = 0;
    sm->current_pos = 0;
    sm->lastStepTime = 0;
    sm->minPulseWidth = 1;
    sm->direction = DIRECTION_CCW;
    sm->start_speed = 0;
    sm->stop_speed = 0;
    sm->interrupt_limit = NOT_AT_LIMIT;
    
    sm->lat = lataddr;
    sm->tris = trisaddr;
    sm->dirPin= dirPin;
    sm->stepPin = stepPin;

//    // Init pins arduino
//    pinMode(*stepPin, OUTPUT);
//    if(SHIFTREG_DIRPINS == 0)
//    {
//       pinMode(*dirPin, OUTPUT); 
//    }
    configPinMode(trisaddr, stepPin, OUTPUT); // step
    if(SHIFTREG_DIRPINS == 0)
    {
        configPinMode(trisaddr, dirPin, OUTPUT); // direction
    }
}

int32_t getCurrentPosition(struct StepperMotor *sm)
{
    return sm->current_pos;
}

void setTargetPositon(struct StepperMotor *sm, int32_t target_pos) 
{
    sm->target_pos = target_pos;
}

long distanceToGo(struct StepperMotor *sm)
{
    return sm->target_pos - sm->current_pos;
}
double getAcceleration(struct StepperMotor *sm)
{
    return sm->acceleration;
}
void setAcceleration(struct StepperMotor *sm, double acceleration)
{
    if(acceleration == 0.0)
        return;
    if(acceleration != sm->acceleration)
    {
        sm->c_0 = 0.676 * sm->ft * sqrt(2.0 * sm->alpha / acceleration);  // Equation 15.
        sm->acceleration = acceleration;
    }
}
double getMaxSpeed(struct StepperMotor *sm)
{
    return sm->max_speed;
}
void setMaxSpeed(struct StepperMotor *sm, double max_speed)
{
    if(max_speed < 0)
    {
        max_speed = -max_speed;
    }
    if(sm->max_speed != max_speed)
    {
        sm->c_min = sm->alpha * sm->ft / max_speed;
        sm->max_speed = max_speed;
    }
    
}

/*Cannot set start speed if there's no acceleration known to begin with.
Errors are being introduces because of the use of Equation 8 which doens't imply the Taylor Series approx from Eq 13*/
void setStartSpeed(struct StepperMotor *sm, double start_speed)
{
    if(start_speed < 0)
    {
        start_speed = -start_speed;
    }
    if(start_speed < sm->max_speed)
    {
        sm->start_speed = start_speed;
    }
}
void setStopSpeed(struct StepperMotor *sm, double stop_speed)
{
    if(stop_speed < 0)
    {
        stop_speed = -stop_speed;
    }
    if(stop_speed < sm->max_speed)
    {
        sm->stop_speed = stop_speed;
    }
}
void computeCurrentSpeed(struct StepperMotor *sm)
{

    /*If stepper is not meant to stop at speed 0 (because of low torque at low speeds) then stop at higher speeds.*/
    long stepsToStop;
    if(sm->stop_speed == 0)
    {
        stepsToStop = sm->speed * sm->speed / (2*sm->alpha*sm->acceleration);  // Equation 16
    }
    else
    {
        stepsToStop = (sm->speed-sm->stop_speed)*(sm->speed+sm->stop_speed) / (2*sm->alpha*sm->acceleration);  //EQP1
    }
    

    /*Daca am ajuns la ultimul pas, reinitializeaza valori.*/
    if((distanceToGo(sm) == 0) && (stepsToStop <= 1))
    {
        sm->n_i = 0;
        sm->speed = 0; //c_n has to go to infinity for the speed to go to 0, thus assign it to 0 at the end of each run.
        return;
    }
    /*Daca s-a setat o distanta de parcurs si aceasta este pozitiva atunci...*/
    if(distanceToGo(sm) > 0)
    {
        /*Verifica daca n_i este pozitiv, adica daca se accelereaza*/
        if(sm->n_i > 0)
        {
            /*Daca ne mai ajunge distanta de parcurs cat de deceleram atunci decelereaza*/
            if(stepsToStop >= distanceToGo(sm))
            {
                if(sm->stop_speed == 0)
                {
                    sm->n_i = -stepsToStop; //Se decelereaza cu aceasi valoare a acceleratiei doar ca negativa.
                }
                else
                {
                    sm->n_i = -(sm->speed * sm->speed / (2*sm->alpha*sm->acceleration)); 
                }
            }
        }
    }
    /*Daca s-a setat o distanta de parcus si aceasta este negativa atunci...*/
    if(distanceToGo(sm) < 0)
    {
        /*Verifica daca n_i este negativ, adica daca se decelereaza*/
        if(sm->n_i > 0)
        {
            if(stepsToStop >= -distanceToGo(sm))
            {
                if(sm->stop_speed == 0)
                {
                    sm->n_i = -stepsToStop; // Se accelereaza cu aceasi valoare a deceleratiei doar ca pozitiva
                }
                else
                {
                    sm->n_i = -(sm->speed * sm->speed / (2*sm->alpha*sm->acceleration)); 
                }
            }
        }
    }
    /*Setup first step of the run.*/
    if(sm->n_i == 0)
    {
        /*Stepper makes noise at low speed because of low torque. Start from higher speeds to solve issue.*/
        if(sm->start_speed == 0)
        {
            sm->c_n = sm->c_0;
        }
        else
        {
            /*Adds approximations error because Eq13 is the result of applying Taylor Series to Eq8. */
            sm->n_i = sm->start_speed*sm->start_speed / (2 * sm->alpha * sm->acceleration);  // Equation 16
            sm->c_n = sm->c_0/0.676 * (sqrt(sm->n_i+1) - sqrt(sm->n_i));  // Equation 8
        }

        if(distanceToGo(sm) > 0)
        {
            sm->direction = DIRECTION_CW;
        }
        else if(distanceToGo(sm) < 0)
        {
            sm->direction = DIRECTION_CCW;
        }
    }
    else
    {
        sm->c_n = sm->c_n - 2*sm->c_n/(4*sm->n_i+1); // Equation 13
        sm->c_n = fmax(sm->c_n, sm->c_min);
    }
    sm->n_i++;
    sm->speed = sm->alpha*sm->ft/sm->c_n;
    if(sm->direction == DIRECTION_CCW)
        sm->speed = -sm->speed;
   
}

void run(struct StepperMotor *sm)
{
    /*If starting speed is 0, We need to asign c_n to c_0 then start stepping. Else c_n aleady has a value.*/
    if(sm-> speed == 0)
    {
        computeCurrentSpeed(sm);
    }
    
    while(distanceToGo(sm)!= 0)
    {
        if(step(sm))  // Try and go for a step.
        {
            
            computeCurrentSpeed(sm);
            if(sm->ft == 1E6)
            {
                sm->delta_t = sm->c_n;
            }
            else
                sm->delta_t = sm->c_n * 1E6 / sm->ft;
        }
    }
}

uint8_t step(struct StepperMotor *sm)
{
    uint32_t time;
    time = getMicros();
    if(time - sm->lastStepTime >= sm->delta_t)
    {
        if(sm->interrupt_limit == LIMIT_REACHED)  // Check if the angular position of the stepper reached its limit before stepping.
        {
            emergencyStop(sm);
            return FALSE;
        }

        stepSignal(sm);    
        sm->lastStepTime = time;
        if(distanceToGo(sm) > 0)
            sm->current_pos++;
        else
            sm->current_pos--;


        return TRUE;
    }
    return FALSE;
}


void stepSignal(struct StepperMotor *sm)
{
    if(SHIFTREG_DIRPINS == 1)
    {
        sr_writestate(sm->dirPin, sm->direction);
    }
    else if(SHIFTREG_DIRPINS == 0)
    {
        configPin(sm->lat, sm->dirPin, sm->direction);
    }
    configPin(sm->lat, sm->stepPin, HIGH);

    // delayMicroseconds(sm->minPulseWidth);
    __delay_us(1); // Need more work to do, but for now it's good...
    
     configPin(sm->lat, sm->stepPin, LOW);
}


void emergencyStop(struct StepperMotor *sm)
{
    sm->target_pos = sm->current_pos;
    sm->n_i = 0;
    sm->speed = 0;
}

