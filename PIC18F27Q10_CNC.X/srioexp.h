/*
SN74HC595N Pin info:
    SRCLR(0L Active) must be on high always. "SRCLR" = Shift Register Clear.
    RCLK(1L Active) -> The clock of the storage register. At rising edge, it commands
                    storing bistabile outputs into the storage units.(Register Clock)
    SRCLK(1L Active) -> Shifting the data within SER pin. (Shift Register Clock)
    SER(1L Active) -> Serial input.
    OE(0L Active) -> If low it copies the outputs of the storage registers. If high, puts the outputs in high impedance mode.

External circuits to SN74HC595N. (!)
    RCLK = !SRCLK -> A not gate has to be connected externally to the shift register between SRCLK and RCLK pin
    in order for this code to work.
    Both SRCLK and RCLK are active on rising edge. If SRCLK == HIGH then RCLK == LOW. Data is shifted within the flipflops but at the
    output the old values are still present. When SRCLK goes LOW, RCLK goes HIGH and the data from flipflops is stored within the storage
    registers and the data is available at output.
    Conclusion: Writing HIGH on SRCLK then LOW on SRCLK means SER goes dirrectly to output and data is shifted. O0 -> SER, O7 is lost.
*/

#ifndef SRIOEXP_H
#define SRIOEXP_H

#include <xc.h>
#include "utilp18.h"

#define SHIFT_REGISTER_SIZE 8 
#define STEADY_TIME 10  // microseconds

#define SR_PIN_0 0
#define SR_PIN_1 1
#define SR_PIN_2 2
#define SR_PIN_3 3
#define SR_PIN_4 4
#define SR_PIN_5 5
#define SR_PIN_6 6
#define SR_PIN_7 7

/*
    Store addresses of the const int variables defined for the pins to use.
*/
static uint8_t srclk;  // clock pin 
static uint8_t oe;    // output enable
static uint8_t ser;    // serial input
static volatile uint8_t *sr_tris;    // serial input
static volatile uint8_t *sr_lat;    // serial input
static uint8_t sr_mask = 0b00;  // The mask to be written on the shift register.

/*
    Configure the pins used by Shift Register. Pins will be initiated as OUTPUT on LOW state.
*/
void sr_pinConfig(volatile uint8_t *trisaddr, volatile uint8_t *lataddr,
        const uint8_t serPin,  const uint8_t srclkPin, const uint8_t oePin);

/*
    Set a bit within the sr_mask
*/
void sr_set_bit(uint8_t n_bit);  // Shift register set bit


/*
    Reset a bit within the sr_mask
*/
void sr_reset_bit(uint8_t n_bit);


/*
    Read bit from mask. Use only within the lib. Not for external use.
*/
uint8_t _mask_read_bit(uint8_t n_bit);


/*
    Physically copy sr_mask into the shift register
*/
void sr_writemask();


/*
    Both set a bit within the sr_mask and psysically write it at outputs.
*/
void sr_setnconfig_bit(uint8_t n_bit);


/*
    Both reset a bit within the sr_mask and psysically write it at outputs.
*/
void sr_resetnconfig_bit(uint8_t n_bit);

/*
    Enable outputs.
*/
void sr_output_enable();

/*
    Disable outputs. Outputs will be in an high impedance state.
*/
void sr_output_disable();

/*
    Changes the state of the pin at n_bit position with "state". "state" is either HIGH or LOW.
*/

void sr_writestate(uint8_t n_bit, uint8_t state);
#endif