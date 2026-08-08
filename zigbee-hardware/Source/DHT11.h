#ifndef DHT11_H
#define DHT11_H

#include <ioCC2530.h>

typedef unsigned char uchar;
typedef unsigned int  uint;

#define DATA_PIN    P0_7
#define DATA_BIT    0x80

extern uchar ucharFLAG, uchartemp;
extern uchar shidu_shi, shidu_ge;
extern uchar wendu_shi, wendu_ge;

extern uchar ucharT_data_H, ucharT_data_L;
extern uchar ucharRH_data_H, ucharRH_data_L;
extern uchar ucharcheckdata;

extern uchar ucharT_data_H_temp, ucharT_data_L_temp;
extern uchar ucharRH_data_H_temp, ucharRH_data_L_temp;
extern uchar ucharcheckdata_temp, ucharcomdata;

void Delay_us(void);
void Delay_10us(void);
void Delay_ms(uint Time);

void COM(void);
void DHT11(void);

#endif
