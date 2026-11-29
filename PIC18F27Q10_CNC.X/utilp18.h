#ifndef UTILP18_H
#define	UTILP18_H

#include <xc.h> // include processor files - each processor file is guarded. 



#define PORTA_PIN0 0
#define PORTA_PIN1 1
#define PORTA_PIN2 2
#define PORTA_PIN3 3
#define PORTA_PIN4 4
#define PORTA_PIN5 5
#define PORTA_PIN6 6
#define PORTA_PIN7 7

#define PORTB_PIN0 0
#define PORTB_PIN1 1
#define PORTB_PIN2 2
#define PORTB_PIN3 3
#define PORTB_PIN4 4
#define PORTB_PIN5 5
#define PORTB_PIN6 6
#define PORTB_PIN7 7

#define PORTC_PIN0 0
#define PORTC_PIN1 1
#define PORTC_PIN2 2
#define PORTC_PIN3 3
#define PORTC_PIN4 4
#define PORTC_PIN5 5
#define PORTC_PIN6 6
#define PORTC_PIN7 7 

#ifndef OUTPUT
#define OUTPUT 0
#endif

#ifndef INPUT
#define INPUT 1
#endif

#ifndef HIGH
#define HIGH 1
#endif

#ifndef LOW
#define LOW 0
#endif

#ifndef _XTAL_FREQ
#define _XTAL_FREQ 64000000
#endif



volatile uint32_t tmr0_counter = 0;

void EUSART1_write(uint8_t txData);
void configPinMode(volatile uint8_t *tris, uint8_t pin, uint8_t mode);
void configPin(volatile uint8_t *lat, uint8_t pin, uint8_t mode);
uint32_t getMicros(void);


#endif
