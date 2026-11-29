#include "serialcom.h"

/*
 * Note: Script was first made in Arduino then converted to work with
 * PIC18F27Q10.
 */

 /*General Purpose Functions...*/
unsigned char strcompare(char *str1, char *str2)
{
    unsigned char i = 0;
    while((str1[i] == str2[i]) && (str1[i] != '\0'))
    {
      i++;
    }
        
    if(str1[i] == '\0')
        return TRUE;
    else
        return FALSE;
}

uint8_t string_len(char *str)
{
  uint8_t i = 0;
  while(*(str+i) != '\0')
    i++;
  return i;
}

// Slices string 1 and stores result into string 2
void str_slice(char *str1, char *str2, uint8_t start_pos, uint8_t end_pos)
{
  uint8_t i;
  for(i = 0; i < end_pos-start_pos; i++)
  {
    str2[i] = str1[i+start_pos];
  }
  str2[i] = '\0';
}

// Returns first occurence of ch.
uint8_t str_find(char *str1, uint8_t ch)
{
  uint8_t i = 0;
  while(str1[i] != ch && str1[i] != '\0')
  {
    i++;
  }
  return i;
}

/*Tested and working. Both ms->header and ms->body end with '\0'.*/
void read_message(struct message *ms, uint8_t *buffer)
{
  uint8_t i = 0;
  uint8_t message_size = 0;
  
  for(i = 0; i < MAX_HEADER_SIZE-1; i++)
  {
    ms->header[i] = buffer[i];
    if(ms->header[i] != ' ')
    {
      message_size = message_size*10 + ms->header[i] - '0';
    }
  }
  ms->header[i] = '\0';

  if(message_size < MAX_BODY_SIZE-1)  // Last char is end of string '\0'.
  {
    for(i = 0; i < message_size; i++)
    {
      ms->body[i] = buffer[i+MAX_HEADER_SIZE-1];
    }
    ms->body[i] = '\0';
  }
}



/*Tested and working. The input string must end in '\0'. The header sent with it ends with '\0'.*/
void send_message(char *str)
{
  uint8_t i;
  uint8_t message_len;
  char message_header[MAX_HEADER_SIZE];
  message_len = string_len(str);

  i = 0;
  while(message_len)
  {
    message_header[MAX_HEADER_SIZE-i-2] = message_len % 10 + '0';
    message_len = message_len / 10;
    i++;
  }
  while(i < MAX_HEADER_SIZE-1)
  {
    message_header[MAX_HEADER_SIZE-i-2] = BLANKSPACE;
    i++;
  }
  message_header[MAX_HEADER_SIZE-1] = '\0';
  
//  Serial.print(message_header);
//  Serial.print(str);
  if(P18EUSART1)
  {
      message_len = string_len(str);
    for(i = 0; i < MAX_HEADER_SIZE-1 ; i++)
    {
        EUSART1_write(message_header[i]); //utilp18.h
    }
    for(i = 0; i < message_len ; i++)
    {
        EUSART1_write(str[i]); //utilp18.h
    }
  }
}

void pcopy_string(char *str1, char *str2, uint8_t len)
{
  uint8_t i;
  for(i=0 ; i<len; i++)
  {
    str2[i] = str1[i];
  }
  str2[i] = '\0';
}

void ui8_tostr(char *str1, int32_t x)
{
  int16_t i;
  int32_t xc = x;
  if(xc >= 0)
  {
    i = 0;
  }
  else
  {
    i = 1;  // Make space for '-'
    x = -x;
  }

  xc = x;
  
  while(xc/10)
  {
    i++;
    xc/=10;
  }

  str1[i+1] = '\0';
  
  if(x != 0)
  {
    while(x!=0)
    {
      str1[i] = x % 10 + '0';
      x/=10;
      i--;
    }

    if(i == 0)
    {
      str1[i] = '-';
    }
  }
  else
  {
    str1[i] = '0';
  }

}

void str_join(char *str1, char *str2)
{
  uint8_t i;
  uint8_t s1len = string_len(str1);

  for(i=0; str2[i] != '\0'; i++)
  {
    str1[s1len+i] = str2[i];
  }
  str1[i] = '\0';
}