#ifndef serialcom_H
#define serialcom_H

#ifndef BLANKSPACE
#define BLANKSPACE 32  // ASCII encoding for SPACE character.
#endif

#define MAX_HEADER_SIZE 3  // Last Character is '\0'. So header size is actually 2.
#define MAX_BODY_SIZE 50

#ifndef TRUE
#define TRUE 1
#endif

#ifndef FALSE
#define FALSE 0
#endif

#define P18EUSART1 1

#include <xc.h>
#include "utilp18.h"

/*
  Both the message sent and the message received from serial must be in this format: <HEADER><BODY>, where:
    <HEADER> is a 2 digit number coded that contains the exact size of the body.
    <BODY> is the message itself.
    Both the header and the body must fit '\0' as last character.
*/
struct message
{
  char header[MAX_HEADER_SIZE];
  char body[MAX_BODY_SIZE];
};


/*
  Returns 1 if they are the same and 0 if not.
*/
unsigned char strcompare(char *str1, char *str2);

/*
  Get the length of any string smaller than 2^8-1
*/
uint8_t string_len(char *str);

/*
  Copies str1 into str2 from str1[start_pos] to str1[endpos-1]
*/
void str_slice(char *str1, char *str2, uint8_t start_pos, uint8_t end_pos);

/*Returns the index for the first occurence of ch inside str1.
  Ex: str1 = "Apples"
      Calling str_find(str1, 'l') returns the integer 3
*/
uint8_t str_find(char *str1, uint8_t ch);

/*
Read message through serial. The message structure is set so we always know how many bytes we have to receive.
Ex: The message to receive is "hello". The actual stream of bytes that will be received is: " 5hello".
    The function reads the header " 5", gets the length of the actual message then reads that amount of bytes.
    In the end it stores "hello" into message.body.
(!) The whole message to read needs to be physically received when calling this function.
    A way to solve this ,on Arduino, is using a delay right after the condition if(Serial.available()).
(!)(PIC18) Function has been modify to be able to be used with PIC18F27Q10 uC.
*/
void read_message(struct message *ms, uint8_t *buffer);

/*
  Send a message through serial for the one listening.
  The actual strings that are sent (Ex: <HEADER>=" 3\0" and BODY="yes\0") are transmitted using Serial.print() thus
  they MUST end in '\0' so serial algorithm knows how long the string actually is. Otherwise garbage bytes are sent.
 * 
*/
void send_message(char *str);

/*
  Partially copy a string 
  str1 = from string
  str2 = tostring
  str2 must be of length len+1 because of the need to store '\0'.s
*/
void pcopy_string(char *str1, char *str2, uint8_t len);

void ui8_tostr(char *str1, int32_t x);

void str_join(char *str1, char *str2);

#endif