/*
 * File:   utilp18.c
 * Author: racov
 *
 * Created on June 22, 2023, 1:20 PM
 */

#include "utilp18.h"

/*PIC18F27Q10 EUSART Functions*/
void EUSART1_write(uint8_t txData)
{
    while(0 == PIR3bits.TX1IF)
    {
        ;
    }

    TX1REG = txData;
}

void configPinMode(volatile uint8_t *tris, uint8_t pin, uint8_t mode)
{
    if(mode == OUTPUT)
    {
        *tris &= ~(1<<pin);
    }
    else if(mode == INPUT)
    {
        *tris |= (1<<pin);
    }
}

void configPin(volatile uint8_t *lat, uint8_t pin, uint8_t mode)
{
    if(mode == LOW)
    {
        *lat &= ~(1<<pin);
    }
    else if(mode == HIGH)
    {
        *lat |= (1<<pin);
    }
}
/*
 * TMR0 works at Fosc/4 = 16/4 = 4Mhz. T = 1/4Mhz = 0.25us
 * Using a prescaler of 16 results in T = 0.25us * 16 = 4us
 * T gives us the period at which TMR0L increments thus the accuracy.
 * 
 * Ex: (2*256 + 100) * 4 = 2 * 1024 + 100 * 4
 * 
 * (!) getMicros works only if TMR0 increments with 4us and overflows over 256
 *     values
 */
uint32_t getMicros(void)
{
    //return (tmr0_counter * MICROSRATIO + TMR0L*51);
    return ((tmr0_counter << 8) + TMR0L) << 2;
}