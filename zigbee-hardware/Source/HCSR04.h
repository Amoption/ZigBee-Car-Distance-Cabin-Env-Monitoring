#ifndef HCSR04_H
#define HCSR04_H

#include "hal_types.h"
#include <ioCC2530.h>

// 定义引脚
// TRIG 发送触发信号 -> P0.6
// ECHO 接收回响信号 -> P0.5
#define HCSR04_TRIG   P0_6
#define HCSR04_ECHO   P0_5

// 函数声明
void HCSR04_Init(void);
uint16 HCSR04_Measure(void);

#endif