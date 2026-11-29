
// PIC18F27Q10 Configuration Bit Settings

// 'C' source line config statements

// CONFIG1L
#pragma config FEXTOSC = HS     // External Oscillator mode Selection bits (HS (crystal oscillator) above 8 MHz; PFM set to high power)
#pragma config RSTOSC = EXTOSC_4PLL// Power-up default value for COSC bits (EXTOSC with 4x PLL, with EXTOSC operating per FEXTOSC bits)

// CONFIG1H
#pragma config CLKOUTEN = OFF   // Clock Out Enable bit (CLKOUT function is disabled)
#pragma config CSWEN = OFF      // Clock Switch Enable bit (The NOSC and NDIV bits cannot be changed by user software)
#pragma config FCMEN = OFF      // Fail-Safe Clock Monitor Enable bit (Fail-Safe Clock Monitor disabled)

// CONFIG2L
#pragma config MCLRE = EXTMCLR  // Master Clear Enable bit (MCLR pin (RE3) is MCLR)
#pragma config PWRTE = ON       // Power-up Timer Enable bit (Power up timer enabled)
#pragma config LPBOREN = OFF    // Low-power BOR enable bit (Low power BOR is disabled)
#pragma config BOREN = SBORDIS  // Brown-out Reset Enable bits (Brown-out Reset enabled , SBOREN bit is ignored)

// CONFIG2H
#pragma config BORV = VBOR_190  // Brown Out Reset Voltage selection bits (Brown-out Reset Voltage (VBOR) set to 1.90V)
#pragma config ZCD = OFF        // ZCD Disable bit (ZCD disabled. ZCD can be enabled by setting the ZCDSEN bit of ZCDCON)
#pragma config PPS1WAY = ON     // PPSLOCK bit One-Way Set Enable bit (PPSLOCK bit can be cleared and set only once; PPS registers remain locked after one clear/set cycle)
#pragma config STVREN = OFF     // Stack Full/Underflow Reset Enable bit (Stack full/underflow will not cause Reset)
#pragma config XINST = OFF      // Extended Instruction Set Enable bit (Extended Instruction Set and Indexed Addressing Mode disabled)

// CONFIG3L
#pragma config WDTCPS = WDTCPS_31// WDT Period Select bits (Divider ratio 1:65536; software control of WDTPS)
#pragma config WDTE = OFF       // WDT operating mode (WDT Disabled)

// CONFIG3H
#pragma config WDTCWS = WDTCWS_7// WDT Window Select bits (window always open (100%); software control; keyed access not required)
#pragma config WDTCCS = SC      // WDT input clock selector (Software Control)

// CONFIG4L
#pragma config WRT0 = OFF       // Write Protection Block 0 (Block 0 (000800-003FFFh) not write-protected)
#pragma config WRT1 = OFF       // Write Protection Block 1 (Block 1 (004000-007FFFh) not write-protected)
#pragma config WRT2 = OFF       // Write Protection Block 2 (Block 2 (008000-00BFFFh) not write-protected)
#pragma config WRT3 = OFF       // Write Protection Block 3 (Block 3 (00C000-00FFFFh) not write-protected)
#pragma config WRT4 = OFF       // Write Protection Block 4 (Block 4 (010000-013FFFh) not write-protected)
#pragma config WRT5 = OFF       // Write Protection Block 5 (Block 5 (014000-017FFFh) not write-protected)
#pragma config WRT6 = OFF       // Write Protection Block 6 (Block 6 (018000-01BFFFh) not write-protected)
#pragma config WRT7 = OFF       // Write Protection Block 7 (Block 7 (01C000-01FFFFh) not write-protected)

// CONFIG4H
#pragma config WRTC = OFF       // Configuration Register Write Protection bit (Configuration registers (300000-30000Bh) not write-protected)
#pragma config WRTB = OFF       // Boot Block Write Protection bit (Boot Block (000000-0007FFh) not write-protected)
#pragma config WRTD = OFF       // Data EEPROM Write Protection bit (Data EEPROM not write-protected)
#pragma config SCANE = OFF      // Scanner Enable bit (Scanner module is NOT available for use, SCANMD bit is ignored)
#pragma config LVP = OFF        // Low Voltage Programming Enable bit (HV on MCLR/VPP must be used for programming)

// CONFIG5L
#pragma config CP = OFF         // UserNVM Program Memory Code Protection bit (UserNVM code protection disabled)
#pragma config CPD = OFF        // DataNVM Memory Code Protection bit (DataNVM code protection disabled)

// CONFIG5H

// CONFIG6L
#pragma config EBTR0 = OFF      // Table Read Protection Block 0 (Block 0 (000800-003FFFh) not protected from table reads executed in other blocks)
#pragma config EBTR1 = OFF      // Table Read Protection Block 1 (Block 1 (004000-007FFFh) not protected from table reads executed in other blocks)
#pragma config EBTR2 = OFF      // Table Read Protection Block 2 (Block 2 (008000-00BFFFh) not protected from table reads executed in other blocks)
#pragma config EBTR3 = OFF      // Table Read Protection Block 3 (Block 3 (00C000-00FFFFh) not protected from table reads executed in other blocks)
#pragma config EBTR4 = OFF      // Table Read Protection Block 4 (Block 4 (010000-013FFFh) not protected from table reads executed in other blocks)
#pragma config EBTR5 = OFF      // Table Read Protection Block 5 (Block 5 (014000-017FFFh) not protected from table reads executed in other blocks)
#pragma config EBTR6 = OFF      // Table Read Protection Block 6 (Block 6 (018000-01BFFFh) not protected from table reads executed in other blocks)
#pragma config EBTR7 = OFF      // Table Read Protection Block 7 (Block 7 (01C000-01FFFFh) not protected from table reads executed in other blocks)

// CONFIG6H
#pragma config EBTRB = OFF      // Boot Block Table Read Protection bit (Boot Block (000000-0007FFh) not protected from table reads executed in other blocks)

// #pragma config statements should precede project file includes.
// Use project enums instead of #define for ON and OFF.

#include <xc.h>
#include "serialcom.h"
#include "utilp18.h"
#include "AccStep.h"
#include "MultipleAccStep.h"
#include "srioexp.h"
void init_uC(void);

/* UART Communication */
void EUSART1_init(void);
uint8_t EUSART1_read(void);
void EUSART1_write(uint8_t txData);
void EUSART1_readstring(void);

/*Timer 0*/
void TMR0_init(void);


/*Interrupts*/
void __interrupt() myISR(void);

/*pin interrupt init*/
void IOC_init(void);

/*EUSART1 Variables*/
volatile uint8_t rx_buff[40];
volatile uint8_t rx_p;
volatile uint8_t rx_lineReady;

/*Timer0 Variables*/
uint8_t tmr0_flag = 0;

/*Communication Variables*/
struct message msg1;
uint8_t is_command;
char str_3[4]; // First three characters out of a string.
char str_coordX[13];  //Worst case: -1234.123456 -> 12 + '\0' -> 13
char str_coordY[13];
double x_coord;
double y_coord;

/*Stepper Motor Variables*/
struct StepperMotor stp1;
struct StepperMotor stp2;
struct StepperMotor stpz;
struct CNC_Control_Steppers ccs;
const uint8_t stepPinx = PORTA_PIN3;  //RA3
const uint8_t stepPiny = PORTA_PIN4;  //RA4
const uint8_t stepPinz = PORTA_PIN5;  //RA5
const uint8_t dirPinx = SR_PIN_0;  // Must use sr_writestate instead of DigitalWrite Shift Register pins
const uint8_t dirPiny = SR_PIN_3;
const uint8_t dirPinz = SR_PIN_6;
const uint8_t xms1 = SR_PIN_1;
const uint8_t xms2 = SR_PIN_2   ;
const uint8_t yms1 = SR_PIN_5;
const uint8_t yms2 = SR_PIN_4;
const uint8_t sleepPin = SR_PIN_7;
uint8_t sleep_flag = 1;

/*Shift Register Variables*/
const uint8_t serPin = PORTA_PIN0;  //RA0
const uint8_t srclkPin = PORTA_PIN2;  //RA1
const uint8_t oePin = PORTA_PIN1;  //RA2

/*Endpoints Variables*/
const uint8_t interruptPinXAxis = PORTC_PIN5; //RC5
const uint8_t interruptPinYAxis = PORTC_PIN4; //RC4
char str_emX[10] = "EMX";
char str_emY[10] = "EMY";
int32_t empos;


/*VARS FOR TEST*/

uint8_t t = 0;

void main(void) {
    uint8_t i = 0;
    
    init_uC();
    EUSART1_init();
    TMR0_init();
    IOC_init();
   
    /* Configure Shift Register used to expand output pins
     * For some reason, first time writing shift register must be doubled
     * then only one instance of sr_writestate will do the job. */
    sr_pinConfig(&TRISA, &LATA, serPin,  srclkPin, oePin);
    sr_writestate(sleepPin, HIGH);
    sr_writestate(sleepPin, HIGH);
    
    
    // Init stepper motor x's struct
    initStepperMotor(&stp1, 1.8, &TRISA, &LATA, dirPinx, stepPinx);
    setAcceleration(&stp1, 2000*1.8/360*2*PI);  //3000 acc...
    setMaxSpeed(&stp1, 1000*1.8/360*2*PI);
    setStartSpeed(&stp1, 500*1.8/360*2*PI);
    setStopSpeed(&stp1, 500*1.8/360*2*PI);
    
    // Init stepper motor y's struct
    initStepperMotor(&stp2, 1.8, &TRISA, &LATA, dirPiny, stepPiny);
    setAcceleration(&stp2, 2000*1.8/360*2*PI);  //3000 acc...
    setMaxSpeed(&stp2, 1000*1.8/360*2*PI);
    setStartSpeed(&stp2, 500*1.8/360*2*PI);
    setStopSpeed(&stp2, 500*1.8/360*2*PI);
    
    // Init stepper motor z's struct
    initStepperMotor(&stpz, 1.8, &TRISA, &LATA, dirPinz, stepPinz);
    setAcceleration(&stpz, 2000*1.8/360*2*PI);  //3000 acc...
    setMaxSpeed(&stpz, 800*1.8/360*2*PI);
    setStartSpeed(&stpz, 500*1.8/360*2*PI);
    setStopSpeed(&stpz, 500*1.8/360*2*PI);
    
    //Init CNC
    init_CCS(&ccs, &stp1, &stp2, &stpz, xms1, xms2, yms1, yms2);
    
    EUSART1_write('s');
    EUSART1_write('\n');
    
    
    while(1)
    {
        if(rx_lineReady == 1)
        {
            rx_lineReady = 0;
            
            if(rx_buff[0] != '\n' && rx_buff[0] != '\r')
            {
                if(rx_buff[0] == 'a')
                {
                    LATB ^= (1<<1); // TOGGLE
                }
                else
                {
                    LATB ^= (1<<1); // TOGGLE
                }
            }
           
            rx_buff[rx_p] = '\0';
            read_message(&msg1, rx_buff);
            is_command = TRUE;
            
            // Reset buffer cursor
            rx_p = 0;
        }
        if(is_command == TRUE)
        {
            is_command = FALSE;
            pcopy_string(msg1.body, str_3, 3);
            if(strcompare(str_3, "G00"))
            {   
                str_slice(msg1.body, str_coordX, str_find(msg1.body, 'X') + 1, str_find(msg1.body, 'Y') - 1);
                str_slice(msg1.body, str_coordY, str_find(msg1.body, 'Y') + 1, str_find(msg1.body, ';'));
                x_coord = strtod(str_coordX, NULL);
                y_coord = strtod(str_coordY, NULL);
                z_up(&ccs);
                run_mm(&ccs, x_coord, y_coord);
                send_message(msg1.body);
            }
            else if(strcompare(str_3, "G01"))
            {
                str_slice(msg1.body, str_coordX, str_find(msg1.body, 'X') + 1, str_find(msg1.body, 'Y') - 1);
                str_slice(msg1.body, str_coordY, str_find(msg1.body, 'Y') + 1, str_find(msg1.body, ';'));
                x_coord = strtod(str_coordX, NULL);
                y_coord = strtod(str_coordY, NULL);
                z_down(&ccs);
                run_mm(&ccs, x_coord, y_coord);
                send_message(msg1.body); 
            }
            else if(strcompare(str_3, "M30"))
            {
                z_up(&ccs);
                run_mm(&ccs, 0, 0);
                send_message(msg1.body);
            }
            else
            {
                send_message(msg1.body);
            }
        }
        if(stp1.interrupt_limit == LIMIT_REACHED)  // What to do when sensor detect that CNC reached it's limit
        {
            IOCCN &= ~(1 << interruptPinXAxis);
            __delay_ms(500);  // Wait a bit, so that direction change won't happen instantaneously.
            empos = emergencyRun(&ccs);  // Take action for the detected emergency.
            ui8_tostr(str_emX+3, empos);
            send_message(str_emX);
            IOCCN |= (1 << interruptPinXAxis);
        }
        if(stp2.interrupt_limit == LIMIT_REACHED)
        {
            IOCCN &= ~(1 << interruptPinYAxis);
            __delay_ms(500);  // Wait a bit, so that direction change won't happen instantaneously.
            empos = -emergencyRun(&ccs); // "Minus comes from the way we defined y_target within run_mm inside MultipleAccStep.c"
            ui8_tostr(str_emY+3, empos);
            send_message(str_emY);
            IOCCN |= (1 << interruptPinYAxis);
        }
    }
}

void __interrupt() myISR(void)
{
    if(PIR0bits.TMR0IF == 1)
    {
        tmr0_counter++;
        PIR0bits.TMR0IF = 0;
    }
    
    if(PIR3bits.RC1IF == 1)
    {
        /*(!) The message received will always end in either '\r\n' or '\n'.*/
        rx_buff[rx_p] = RC1REG;
        if(rx_buff[rx_p] == '\n')
        {
            rx_lineReady = 1;
        }
        else
        {
          rx_p++;
        }
    }
    if(IOCCF5 == 1)
    {
        stp1.interrupt_limit = LIMIT_REACHED;
        IOCCF5 = 0;
    }
    if(IOCCF4 == 1)
    {
        stp2.interrupt_limit = LIMIT_REACHED;
        IOCCF4 = 0;
    }
}


void init_uC(void)
{
    TRISA=0b11111111;
    TRISB=0b11111001; // RB1 is output
    TRISC=0b11111111;
    LATB &= ~(1<<1);
    LATB &= ~(2<<1);
//    TRISC=0b11110011; // RC2 and RC3 DIR and STEP
    
    /*Interrupts*/
    PEIE = 1;
    GIE = 1;
}

void IOC_init(void)
{
    configPinMode(&TRISC, interruptPinXAxis, INPUT);
    configPinMode(&TRISC, interruptPinYAxis, INPUT);
    
    ANSELC &= ~(1<<interruptPinXAxis);
    ANSELC &= ~(1<<interruptPinYAxis);
    
    /*Initializing the interrupt on pins*/
    /*IOCCN - Interrupt-on-Change Negative Edge Register - Page 295*/
    IOCCN |= (1 << interruptPinXAxis);
    IOCCN |= (1 << interruptPinYAxis);
    /*IOCCP - Interrupt-on-Change Positive Edge Register - Page 299*/
    IOCCP &= ~((1 << interruptPinXAxis) | ((1 << interruptPinYAxis)));

    /*PIE0 - Peripheral Interrupt Enable Register 0 - Page 221*/
    IOCCF = 0x00;
    IOCIE = 0; //WARNING CHANGE TI
}

void TMR0_init(void)
{
    /*TMR0H - Timer0 Period/Count High Register - Page 319*/
    TMR0H = 0xFF; //Overflow from 254 to 255 => 255 values
    
    /*TMR0L - Timer0 Period/Count Low Register - Page 320 */
    TMR0L = 0x00;
    
    /*T0CON0 - Timer0 Control Register 0 - Page 317*/
    T0CON0 = 0b10000000; //PostS = 1:1, TMR0-8bit, Enabled
    /*T0CON1 - Timer0 Control Register 1 - Page 318*/
    T0CON1 = 0b01000110; //PreS = 1:16, TMR0-Sync-Fosc/4.
    /*FREQUENCY OF TIMER0 IS 4Mhz/16. */
    
    /*PIR1 - Peripheral Interrupt Request Register 0 - Page 213*/
    PIR0bits.TMR0IF=0;
    /*PIE1 - Peripheral Interrupt Enable Register 0 - Page 221*/
    PIE0bits.TMR0IE=1;
    
}

void EUSART1_init(void)
{
    /*TXxSTA - Transmit Status and Control Register - Page 561 */
    TX1STAbits.TXEN = 1; /* Transmit Enable */
    TX1STAbits.TX9 = 0;
    TX1STAbits.BRGH = 0; /* High Baud Rate Select */
    TX1STAbits.SYNC = 0;
    
    /*BAUDxCON - Baud Rate Control Register - Page 563*/
    BAUD1CONbits.BRG16 = 0; /* 16-bit Baud Rate Generator is used */
    
    /*RCxSTA - Receive Status and Control Register - Page 559*/
    RC1STAbits.SPEN = 1;  /* Serial Port Enable */
    RC1STAbits.CREN = 1;
    RC1STAbits.RX9 = 0;
    
    /*SPxBRG - Baud Rate Determination Register  - Page 543*/
    SP1BRGL = 0x67; /* EX:Baud rate 9600 for 20MHz and BRGH=1 & BRG16=1 => 520 */
    SP1BRGH = 0x00; /* Ex2: 16000000/(16*9600) - 1 */
    
    /*PPS - Peripheral Pin Select Module - Page 301*/
    RC6PPS = 0x09;  // Route TX1 to RC6.
    TRISC &= ~(1<<6); // RC6 is output
    RX1PPS = 0x17;  // Route RX1 to RC7.
    TRISC |= (1<<7); // RC7 is input.
    PORTC &= ~(1<<7);
    ANSELC &= ~(1<<7); // RC7 is digital input.
    
    /*PIR3 - Peripheral Interrupt Request Register 3 - Page 216*/
    PIR3bits.RC1IF=0; // Page539 -> Read only
    
    /*PIE3 - Peripheral Interrupt Enable Register 3 - Page 224*/
    PIE3bits.RC1IE=1;
}



