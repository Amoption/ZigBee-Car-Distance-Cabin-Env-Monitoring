#include "HCSR04.h"
#include "OnBoard.h" // 需要用到里面的 MicroWait

// 初始化函数
void HCSR04_Init(void)
{
  // 配置 P0.6 为输出 (TRIG)
  P0SEL &= ~0x40; // 普通IO
  P0DIR |= 0x40;  // 输出模式
  HCSR04_TRIG = 0; // 拉低

  // 配置 P0.5 为输入 (ECHO)
  P0SEL &= ~0x20; // 普通IO
  P0DIR &= ~0x20; // 输入模式
  // P0INP 默认通常是上拉或三态，对于输入通常默认即可，或者显式设为下拉
}

// 测距函数，返回单位：cm
uint16 HCSR04_Measure(void)
{
  uint16 count = 0;
  
  // 1. 发送至少 10us 的高电平触发信号
  HCSR04_TRIG = 1;
  MicroWait(20); // 延时20us，保证触发
  HCSR04_TRIG = 0;
  
  // 2. 等待 ECHO 变高 (超时保护，防止死循环卡死ZigBee)
  // 这里的 20000 是个估算值，防止传感器没插好导致程序卡死
  uint16 timeout = 20000; 
  while (!HCSR04_ECHO && timeout--); 
  
  if (timeout == 0) return 0; // 超时未响应，返回0

  // 3. 测量高电平持续时间
  // 只要 ECHO 是高电平，就一直计数
  while (HCSR04_ECHO)
  {
    MicroWait(10); // 每次延时10微秒（分辨率）
    count++;
    
    // 超过一定数值（比如4米外）就强行退出，防止卡死
    if (count > 3000) break; 
  }
  
  // 4. 计算距离
  // 声音速度 340m/s = 0.034cm/us
  // 距离 = (时间 * 速度) / 2
  // 我们每次 count 代表 10us（加上循环本身的开销，大约 12~15us 左右，这里粗略计算）
  // 这是一个经验公式，你可以根据实测微调这个系数 (0.2 左右)
  // 公式推导：count * 10us * 34000cm/s / 1000000 / 2 ≈ count * 0.17
  // 考虑到循环指令时间，通常除以 58 (us) 得到 cm，或者 count * 系数
  
  uint16 distance = (uint16)(count * 0.25); // 系数 0.25 是经验值，可根据实测调整
  
  return distance;
}