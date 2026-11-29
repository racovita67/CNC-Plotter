#include "srioexp.h"

/*
 * Note: Script was first made in Arduino then converted to work with
 * PIC18F27Q10.
 */

void sr_pinConfig(volatile uint8_t *trisaddr, volatile uint8_t *lataddr,
        const uint8_t serPin,  const uint8_t srclkPin, const uint8_t oePin)
{
    srclk = srclkPin;
    oe = oePin;
    ser = serPin;
    
    sr_tris = trisaddr;
    sr_lat = lataddr;
    /*Code was first made in arduino then converted to PIC18F27Q10*/
    configPinMode(sr_tris, srclk, OUTPUT);
    configPinMode(sr_tris, oe, OUTPUT);
    configPinMode(sr_tris, ser, OUTPUT);

    configPin(sr_lat, ser, LOW);
    configPin(sr_lat, srclk, HIGH);
    configPin(sr_lat, oe, LOW);
}

void sr_set_bit(uint8_t n_bit)  // Shift register set bit
{
    sr_mask |= (0x01<<n_bit);
}

void sr_reset_bit(uint8_t n_bit)
{
    sr_mask &= ~(0x01<<n_bit);
}

uint8_t _mask_read_bit(uint8_t n_bit) 
{
    return (sr_mask >> n_bit) & 1U;
}

void sr_writemask()
{
    uint8_t i;
    configPin(sr_lat, oe, HIGH);
    __delay_us(STEADY_TIME);
    for(i=0 ; i<SHIFT_REGISTER_SIZE ; i++)
    {
        configPin(sr_lat, ser, _mask_read_bit(SHIFT_REGISTER_SIZE-i-1));
        __delay_us(STEADY_TIME);
        configPin(sr_lat, srclk, HIGH);  // Generate clock for shift register.
        __delay_us(STEADY_TIME);
        configPin(sr_lat, srclk, LOW);
        __delay_us(STEADY_TIME);
    }
    configPin(sr_lat, oe, LOW);  // Output Enable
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
    configPin(sr_lat, oe, LOW);  // Output Enable
}

void sr_output_disable()
{
    configPin(sr_lat, oe, HIGH);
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