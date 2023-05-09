#include "srioexp.h"

void sr_pinConfig(const int *serPin, const int *srclkPin, const int *oePin)
{
    srclk = srclkPin;
    oe = oePin;
    ser = serPin;

    pinMode(*srclk, OUTPUT);
    pinMode(*oe, OUTPUT);
    pinMode(*ser, OUTPUT);

    digitalWrite(*ser, LOW);
    digitalWrite(*srclk, LOW);
    digitalWrite(*oe, LOW);
}

void sr_set_bit(uint8_t n_bit)  // Shift register set bit
{
    sr_mask |= (1<<n_bit);
}

void sr_reset_bit(uint8_t n_bit)
{
    sr_mask &= ~(1<<n_bit);
}

uint8_t _mask_read_bit(uint8_t n_bit) 
{
    return sr_mask & (0x01 << n_bit);
}

void sr_writemask()
{
    uint8_t i;
    digitalWrite(*oe, HIGH);  // Make outputs of high impedance.
    for(i=0 ; i<SHIFT_REGISTER_SIZE ; i++)
    {
        digitalWrite(*ser, _mask_read_bit(SHIFT_REGISTER_SIZE-i-1));  // Serial data for shift register.
        delayMicroseconds(STEADY_TIME);
        digitalWrite(*srclk, HIGH);  // Generate clock for shift register.
        delayMicroseconds(STEADY_TIME);
        digitalWrite(*srclk, LOW);
        delayMicroseconds(STEADY_TIME);
    }
    digitalWrite(*oe, LOW);  // Output Enable
}

void sr_setnconfig_bit(uint8_t n_bit)
{
    sr_set_bit(n_bit);
    sr_writemask();
}

void sr_resetnconfig_bit(uint8_t n_bit)
{
    sr_reset_bit(n_bit);
    sr_writemask();
}

void sr_output_enable()
{
    digitalWrite(*oe, LOW);
}

void sr_output_disable()
{
    digitalWrite(*oe, HIGH);
}

void sr_writestate(uint8_t n_bit, uint8_t state)
{
    if(state == HIGH)
    {
        sr_setnconfig_bit(n_bit);
    }
    else if(state == LOW)
    {
        sr_resetnconfig_bit(n_bit);
    }
}
/*
Test commands

14G00 X0.0 Y0.0;

15G00 X0.0 Y70.0;
16G00 X0.0 Y-70.0;


15G00 X70.0 Y0.0;
16G00 X-70.0 Y0.0;
17G00 X-100.0 Y0.0;

*/