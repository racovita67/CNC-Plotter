#ifndef usbcom_H
#define usbcom_H

#include <Arduino.h>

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

struct message
{
  char header[MAX_HEADER_SIZE];
  char body[MAX_BODY_SIZE];
};

/*
Both the message sent and the message received from serial must be in this format: <HEADER><BODY>, where:
  <HEADER> is a 2 digit number coded that contains the exact size of the body.
  <BODY> is the message itself.
*/


/*
Returns 1 if they are the same and 0 if not.
*/
unsigned char strcompare(char *str1, char *str2);

/*
Read message through serial. The message structure is set so we always know how many bytes we have to receive.
Ex: The message to receive is "hello". The actual stream of bytes that will be received is: " 5hello".
    The function reads the header " 5", gets the length of the actual message then reads that amount of bytes.
    In the end it stores "hello" into message.body.
*/
void read_message(struct message *ms);

/*
Get the length of any string smaller than 2^8-1
*/
uint8_t string_len(char *str);

/*
Send a message through serial for the one listening.
*/
void send_message(char *str);

void str_slice(char *str1, char *str2, uint8_t start_pos, uint8_t end_pos);
uint8_t str_find(char *str1, uint8_t ch);
#endif