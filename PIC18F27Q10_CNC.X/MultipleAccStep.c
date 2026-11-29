#include "MultipleAccStep.h"

void init_CCS(struct CNC_Control_Steppers *ccs, struct StepperMotor *smx, struct StepperMotor *smy, struct StepperMotor *smz,
        const uint8_t xms1, const uint8_t xms2, const uint8_t yms1, const uint8_t yms2)
{
    ccs->smv[0] = smx;
    ccs->smv[1] = smy;
    ccs->smz = smz;
    ccs->emergencyMM = 5;

    ccs->x_microstepping = 1;
    ccs->y_microstepping = 1;
    ccs->xms1 = xms1;
    ccs->yms1 = yms1;
    ccs->xms2 = xms2;
    ccs->yms2 = yms2;
    if(SHIFTREG_MSPINS == 0)
    {
//        pinMode(*(ccs->xms1), OUTPUT);
//        pinMode(*(ccs->xms2), OUTPUT);
//        pinMode(*(ccs->yms1), OUTPUT);
//        pinMode(*(ccs->yms2), OUTPUT);
//        digitalWrite(*(ccs->xms1), LOW);
//        digitalWrite(*(ccs->xms2), LOW);
//        digitalWrite(*(ccs->yms1), LOW);
//        digitalWrite(*(ccs->yms2), LOW);
        ; // UNIMPLEMENTED FOR PIC18F27Q10, ONLY WORKS IN ARDUINO.
    }
    else if(SHIFTREG_MSPINS == 1)
    {
        sr_reset_bit(ccs->xms1);
        sr_reset_bit(ccs->xms2);
        sr_reset_bit(ccs->yms1);
        sr_reset_bit(ccs->yms2);
        sr_writemask();
    }

    ccs->mm_per_step = MILIMETERS_PER_REV/(2*PI/ccs->smv[0]->alpha);
}


int32_t mmToSteps(struct CNC_Control_Steppers *ccs, double mm)
{
    return round(mm/ccs->mm_per_step);
}
double stepsToMM(struct CNC_Control_Steppers *ccs, double steps)
{
    return steps*ccs->mm_per_step;
}

int32_t emergencyRun(struct CNC_Control_Steppers *ccs)
{
    uint8_t i;
    int32_t newPos;
    for(i=0; i<STEPPER_N ; i++)
    {
        if(ccs->smv[i]->interrupt_limit == LIMIT_REACHED)  // Find the motor that reached the limit.
        {
            ccs->smv[i]->interrupt_limit = NOT_AT_LIMIT;  // Reset flag so that motor is not stuck endlessly.
            if(ccs->smv[i]->direction == DIRECTION_CCW)  // Verify which sensor fired by analysing the direction stepper was going...
            {
                newPos = getCurrentPosition(ccs->smv[i]) + mmToSteps(ccs, ccs->emergencyMM);
            }
            else if(ccs->smv[i]->direction == DIRECTION_CW)
            {
                newPos = getCurrentPosition(ccs->smv[i]) - mmToSteps(ccs, ccs->emergencyMM);
            }
            
            setTargetPositon(ccs->smv[i], newPos);
            run(ccs->smv[i]);
        }
    }
    return newPos;
}

void z_down(struct CNC_Control_Steppers *ccs)
{
    setTargetPositon(ccs->smz, -400);
    run(ccs->smz);
    __delay_ms(100);
}

void z_up(struct CNC_Control_Steppers *ccs)
{
    setTargetPositon(ccs->smz, 0);
    run(ccs->smz);
    __delay_ms(100);
}

//mm = milimeters
//x_pos is in mm
//y_pos is in mm
void run_mm(struct CNC_Control_Steppers *ccs, double x_target_mm, double y_target_mm)
{
    int32_t x_target;
    int32_t y_target;
    //Set the amount of steps from mm
    x_target = round(x_target_mm/ccs->mm_per_step); // Transofmation of mm into steps
    y_target = -round(y_target_mm/ccs->mm_per_step); // Transformation of mm into steps

    #if 0 //For debugging
        Serial.println("--run_mm----");
        Serial.print("Xcurrentpos=");Serial.print(getCurrentPosition(ccs->smv[0]));Serial.print("\tYcurrentpos=");Serial.println(getCurrentPosition(ccs->smv[1]));
        Serial.print("Xtarget=");Serial.print(x_target);Serial.print("\tYtarget=");Serial.println(y_target);
        Serial.println("--run_mm end----");
    #endif
    
    if(x_target == 0 && y_target == 0) //When coming home, do it one axis at a time.
    {
        setTargetPositon(ccs->smv[0], 0);
        run(ccs->smv[0]);
        __delay_ms(100);
        setTargetPositon(ccs->smv[1], 0);
        run(ccs->smv[1]);
    }
    else if(getCurrentPosition(ccs->smv[1]) == y_target)  // Line on X Axis
    {
        setTargetPositon(ccs->smv[0], x_target);
        run(ccs->smv[0]);
    }
    else if(getCurrentPosition(ccs->smv[0]) == x_target)  // Line on Y Axis
    {
        setTargetPositon(ccs->smv[1], y_target);
        run(ccs->smv[1]);
    }
    else
    {
        setTargetPositon(ccs->smv[0], x_target);
        setTargetPositon(ccs->smv[1], y_target);
        if((REPOSITION_SAFEMODE == TRUE) && (getCurrentPosition(ccs->smz) == 0))
        {
            run(ccs->smv[0]);
            run(ccs->smv[1]);
        }
        else
        {
            set_x_microstepping(ccs, 1);
            set_y_microstepping(ccs, 1);
            run_constant_speed(ccs);
        }
    }

}


uint8_t get_x_ms(struct CNC_Control_Steppers *ccs)
{
    return ccs->x_microstepping;
}
uint8_t get_y_ms(struct CNC_Control_Steppers *ccs)
{
    return ccs->y_microstepping;
}

void set_x_microstepping(struct CNC_Control_Steppers *ccs, uint8_t microstep)
{
    if(microstep)
    {
        if(microstep == 1)
        {
            ccs->x_microstepping = 1;
            if(SHIFTREG_MSPINS == 0)
            {
//                digitalWrite(*(ccs->xms1), LOW);
//                digitalWrite(*(ccs->xms2), LOW);
                ;
            }
            else if(SHIFTREG_MSPINS == 1)
            {
                sr_writestate(ccs->xms1, LOW);
                sr_writestate(ccs->xms2, LOW);
            }

        }
        else if(microstep == 2)
        {
            ccs->x_microstepping = 2;
            if(SHIFTREG_MSPINS == 0)
            {
                
//                digitalWrite(*(ccs->xms1), HIGH);
//                digitalWrite(*(ccs->xms2), LOW);
                ;
            }

            else if(SHIFTREG_MSPINS == 1)
            {
                sr_writestate(ccs->xms1, HIGH);
                sr_writestate(ccs->xms2, LOW);
            }
        }
        else if(microstep == 4)
        {
            ccs->x_microstepping = 4;
            if(SHIFTREG_MSPINS == 0)
            {
//                digitalWrite(*(ccs->xms1), LOW);
//                digitalWrite(*(ccs->xms2), HIGH);
                ;
            }

            else if(SHIFTREG_MSPINS == 1)
            {
                sr_writestate(ccs->xms1, LOW);
                sr_writestate(ccs->xms2, HIGH);
            }
        }
        else if(microstep == 8)
        {
            ccs->x_microstepping = 8;
            if(SHIFTREG_MSPINS == 0)
            {
//                digitalWrite(*(ccs->xms1), HIGH);
//                digitalWrite(*(ccs->xms2), HIGH);
                ;
            }

            else if(SHIFTREG_MSPINS == 1)
            {
                sr_writestate(ccs->xms1, HIGH);
                sr_writestate(ccs->xms2, HIGH);
            }
        }
    }
}
void set_y_microstepping(struct CNC_Control_Steppers *ccs, uint8_t microstep)
{
    if(microstep)
    {
        if(microstep == 1)
        {
            ccs->y_microstepping = 1;
            if(SHIFTREG_MSPINS == 0)
            {
//                digitalWrite(*(ccs->yms1), LOW);
//                digitalWrite(*(ccs->yms2), LOW);
                ;
            }
            else if (SHIFTREG_MSPINS == 1)
            {
                sr_writestate(ccs->yms1, LOW);
                sr_writestate(ccs->yms2, LOW);
            }
        }
        else if(microstep == 2)
        {
            ccs->y_microstepping = 2;
            if(SHIFTREG_MSPINS == 0)
            {
//                digitalWrite(*(ccs->yms1), HIGH);
//                digitalWrite(*(ccs->yms2), LOW);
                ;
            }
            else if (SHIFTREG_MSPINS == 1)
            {
                sr_writestate(ccs->yms1, HIGH);
                sr_writestate(ccs->yms2, LOW);
            }
        }
        else if(microstep == 4)
        {
            ccs->y_microstepping = 4;
            if(SHIFTREG_MSPINS == 0)
            {
//                digitalWrite(*(ccs->yms1), LOW);
//                digitalWrite(*(ccs->yms2), HIGH);
                ;
            }
            else if (SHIFTREG_MSPINS == 1)
            {
                sr_writestate(ccs->yms1, LOW);
                sr_writestate(ccs->yms2, HIGH);
            }
        }
        else if(microstep == 8)
        {
            ccs->y_microstepping = 8;
            if(SHIFTREG_MSPINS == 0)
            {
//                digitalWrite(*(ccs->yms1), HIGH);
//                digitalWrite(*(ccs->yms2), HIGH);
                ;
            }
            else if (SHIFTREG_MSPINS == 1)
            {
                sr_writestate(ccs->yms1, HIGH);
                sr_writestate(ccs->yms2, HIGH);
            }
        }
    }
}
 
// Drawing slopes.
void run_constant_speed(struct CNC_Control_Steppers *ccs)
{
    uint8_t i;
    uint8_t m = 1; // Microstepping factor for dividing the slope.
    uint8_t valid_slope = TRUE;
    uint32_t start_distance;
    float slope;
    double ms_ratio;
    double last_start_speed[2];  // Previous start speed values
    double last_ms[2];  // Previous microstepping values

    /*Save the variables that MUST not be changed by the function when returning from it.*/
    last_ms[0] = get_x_ms(ccs);
    last_ms[1] = get_y_ms(ccs);
    for(i = 0; i < 2 ; i++)
    {
        last_start_speed[i] = ccs->smv[i]->start_speed;
    }


    // Compute the slope of the line to draw...
    slope = (float)(distanceToGo(ccs->smv[1]))/(distanceToGo(ccs->smv[0]));
    if(slope < 0)
    {
        slope = - slope;
    }
    /*
    Set maximum speed on the axis which has longer to travel: Y for slope > 1, X for slope < 1
    Increase the microstep on the axis which has less to travel. 
    Further implementations:
        - Allow decreasing the microstep on the axis which has more to travel.
        - Make a judgement to when you'll rather increase or decrease the microstep on the axes.
    */
    if(slope >= 1) // More movement on Y Axis than on X Axis
    {
        start_distance = distanceToGo(ccs->smv[0]);  // Store initial distance of X Axis
        setStartSpeed(ccs->smv[1], MAX_CONSTANT_SPEED);  // Set speed on Y axis to be the maximum speed
        while ((slope / m) > 2)  // If slope is greater than 2, compute X microstepping value
        {
            m *= 2;
        }
        if(get_y_ms(ccs)*m > MAX_MS)  // Check if max microstepping value have been reached.
        {
            m = MAX_MS/get_y_ms(ccs);
            valid_slope = FALSE;
        }
        if(valid_slope)
        {
            set_x_microstepping(ccs, get_y_ms(ccs)*m);  // Set microstepping on X Axis
            ms_ratio = (double)get_y_ms(ccs)/get_x_ms(ccs);  // Compute the microstepping ratio between the 2 Axis
            setStartSpeed(ccs->smv[0], ccs->smv[1]->start_speed/slope/ms_ratio);  // Compensate the speed gain caused by microstepping
            ccs->smv[0]->target_pos = ccs->smv[0]->current_pos + distanceToGo(ccs->smv[0])*m;  // Compensate the distance loss caused by microstepping
        }

    }
    else if(slope < 1)
    {
        start_distance = distanceToGo(ccs->smv[1]);  // Store initial distance of Y axis
        setStartSpeed(ccs->smv[0], MAX_CONSTANT_SPEED);  // Set speed on X axis to be max speed

        while ((slope * m) < 0.5)  // If slope is less than 0.5, compute Y microstepping value
        {
            m *= 2;
        }
        if(get_x_ms(ccs)*m > MAX_MS)  // Check if max microstepping value have been reached.
        {
            m = MAX_MS/get_x_ms(ccs);
            valid_slope = FALSE;
        }
        if(valid_slope)
        {
            set_y_microstepping(ccs, get_x_ms(ccs)*m);  // Set microstepping on Y Axis
            ms_ratio = (double)get_y_ms(ccs)/get_x_ms(ccs);  // Recompute the microstepping ratio between the 2 Axis
            setStartSpeed(ccs->smv[1], ccs->smv[0]->start_speed*slope*ms_ratio);  // Compensate the speed gain caused by microstepping
            ccs->smv[1]->target_pos = ccs->smv[1]->current_pos + distanceToGo(ccs->smv[1])*m;  // Compensate the distance loss caused by microstepping
        }
    }
    
    #if 0 // Testing
        Serial.print("Slope=");Serial.print(slope);Serial.print("\tSlope(deg)=");Serial.println(atan(slope)*(360/2/PI));
        Serial.print("xms=");Serial.print(get_x_ms(ccs));Serial.print("\tyms=");Serial.println(get_y_ms(ccs));
        Serial.print("x_targetpos=");Serial.print(ccs->smv[0]->target_pos);Serial.print("\ty_targetpos=");Serial.println(ccs->smv[1]->target_pos);
        Serial.print("StartSpeed X=");Serial.print(ccs->smv[0]->start_speed/1.8*360/2/PI);Serial.print("\tStartSpeed Y=");Serial.println(ccs->smv[1]->start_speed/1.8*360/2/PI);
        Serial.println("-------");
    #endif

    if(valid_slope)
    {
        for(i = 0 ; i < 2 ; i++)
        {
            computeCurrentSpeed(ccs->smv[i]);
            ccs->smv[i]->delta_t = ccs->smv[i]->c_n;
        }
        while(distanceToGo(ccs->smv[0]) != 0 || distanceToGo(ccs->smv[1]) != 0)
        {
            if(distanceToGo(ccs->smv[0]) != 0)
            {
                step(ccs->smv[0]);
            }
            if(distanceToGo(ccs->smv[1]) != 0)
            {
                step(ccs->smv[1]);
            }
        }

        for(i = 0 ; i < 2 ; i++)
        {
            ccs->smv[i]->n_i = 0;
        }

        /*Distance was increased while choosing microstepping mode. Return it to the real travelled value.*/
        if(slope >= 2)
            ccs->smv[0]->current_pos = ccs->smv[0]->current_pos - start_distance*(m-1);
        else if(slope <= 0.5)
            ccs->smv[1]->current_pos = ccs->smv[1]->current_pos - start_distance*(m-1);
    }

    /*Restore the variables that MUST not get changed by the function.*/
    set_x_microstepping(ccs, last_ms[0]);
    set_y_microstepping(ccs, last_ms[1]);
    for(i = 0; i < 2 ; i++)
    {
        ccs->smv[i]->start_speed = last_start_speed[i];
    }
}




/*
Start & Stop Speeds must be 0.
WARNING: Arduino might not have enough processing power for this function.
*/
void run_slope(struct CNC_Control_Steppers *ccs)
{
    uint8_t i;
    float slope;
    // Compute the slope of the line to draw...
    slope = (float)(distanceToGo(ccs->smv[1]))/(distanceToGo(ccs->smv[0]));
    if(slope < 0)
    {
        slope = - slope;
    }
    #if 1
    if(slope > 1)
    {
        setAcceleration(ccs->smv[0], getAcceleration(ccs->smv[1])/slope);
        setMaxSpeed(ccs->smv[0], getMaxSpeed(ccs->smv[1])/slope);
    }
    else if(slope < 1)
    {
        setAcceleration(ccs->smv[1], getAcceleration(ccs->smv[0])*slope);
        setMaxSpeed(ccs->smv[1], getMaxSpeed(ccs->smv[0])*slope);
    }
    #endif

    #if 0
        Serial.print("Slope = "); Serial.println(slope);
        Serial.print("X Acceleration = ");Serial.println(getAcceleration(ccs->smv[0]));
        Serial.print("Y Acceleration = ");Serial.println(getAcceleration(ccs->smv[1]));
        Serial.print("X Max Speed = ");Serial.println(getMaxSpeed(ccs->smv[0]));
        Serial.print("Y Max Speed = ");Serial.println(getMaxSpeed(ccs->smv[1]));
    #endif

    for(i = 0 ; i < STEPPER_N ; i++)
    {
        if(ccs->smv[i]->speed == 0)
        {
            computeCurrentSpeed(ccs->smv[i]);
        }
    }
    while(distanceToGo(ccs->smv[1]) != 0)
    {
        for(i = 0 ; i < STEPPER_N ; i++)
        {
            if(step(ccs->smv[i]))
            {
                computeCurrentSpeed(ccs->smv[i]);
                if(ccs->smv[i]->ft == 1E6)
                {
                    ccs->smv[i]->delta_t = ccs->smv[i]->c_n;
                }
                else
                {
                    ccs->smv[i]->delta_t = ccs->smv[i]->c_n*1E6/ccs->smv[i]->ft;
                }
            }
        }
        #if 0
            if(distanceToGo(ccs->smv[0]) == 0)
            {
                Serial.print("YDistanceTo = ");Serial.println(distanceToGo(ccs->smv[1]));
            }
        #endif
    }
}



void run_sync(struct CNC_Control_Steppers *ccs)
{
    uint8_t i;
    if(ccs->smv[0]->start_speed == ccs->smv[1]->start_speed)
    {
        for(i = 0 ; i < STEPPER_N; i++)
        {
            computeCurrentSpeed(ccs->smv[i]);
        }
    }

    if(distanceToGo(ccs->smv[0]) == distanceToGo(ccs->smv[1]))
    {
        //distanceToGo(ccs->smv[0]) != 0 results in error at last step.
        while(distanceToGo(ccs->smv[1]) != 0)
        {
            for(i = 0 ; i < STEPPER_N ; i++)
            {
                if(step(ccs->smv[i]))
                {
                    computeCurrentSpeed(ccs->smv[i]);
                    ccs->smv[i]->delta_t = ccs->smv[i]->c_n;
                }
            }
        }
    }
    #if 0
        else
        {
            Serial.print("DistanceTo1 = ");Serial.println(distanceToGo(ccs->smv[0]));
            Serial.print("DistanceTo2 = ");Serial.println(distanceToGo(ccs->smv[1]));
            Serial.print("CurrentPos1 = ");Serial.println(ccs->smv[0]->current_pos);
            Serial.print("CurrentPos2 = ");Serial.println(ccs->smv[1]->current_pos);
            Serial.print("DistanceTo1 = ");Serial.println(distanceToGo(ccs->smv[0]) == distanceToGo(ccs->smv[1]));
        
        }
    #endif
}