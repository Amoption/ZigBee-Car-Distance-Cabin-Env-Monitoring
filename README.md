<div align="center">

# 🚗 基于 ZigBee 的汽车距离检测与座舱环境监测系统

**ZigBee Car Distance & Cabin Environment Monitoring System**

一个打通"传感器 → 无线组网 → 云端 → 多端展示"的完整物联网全栈项目：
CC2530 ZigBee 边缘采集 → MQTT 透传 → Django 云平台 → Web 大屏 / 微信小程序实时监控

</div>

---

## 📌 项目简介

本项目实现了一套车规级物联网监测系统，同时解决两大痛点：

1. **倒车测距盲区** —— 传统后视镜在夜间 / 雨雪 / 低矮障碍物场景下存在巨大视觉盲区，倒车雷达又只能"滴滴"报警，看不到具体距离数值；
2. **座舱环境不可知** —— 夏季暴晒车内温度可达 60℃+，冷链运输也需要恒定温湿度，而市面产品大多把"测距"和"环境监测"割裂。

本系统将 **HC-SR04 超声波测距** 与 **DHT11 温湿度采集** 集成在同一个 ZigBee 终端节点上，通过无线自组网免布线安装，数据一路打通到云端，可用 **Web 大屏** 和 **微信小程序** 随时随地远程查看实时距离与温湿度，并支持历史趋势追溯。

## ✨ 技术亮点

### 1. 软件查询 + 微秒级延时测距，绕开硬件定时器冲突
HC-SR04 测距本质是测量 Echo 高电平宽度，常规做法是使用 CC2530 硬件定时器边沿捕获。但调试中发现 **一旦启用 Timer1 中断，ZigBee 网络就频繁掉线甚至无法入网** —— 深入 Z-Stack 源码后发现，其底层 MAC 层正是用 Timer1 维护通信时隙和 CSMA/CA 算法，应用层抢占会直接破坏协议栈运行环境。

最终改用**纯软件轮询 GPIO + `MicroWait` 微秒级延时**方案，不占用任何硬件定时器：

```c
// 测距核心（HCSR04.c）：软件查询 Echo 高电平宽度
while (HCSR04_ECHO) {
    MicroWait(10);          // 每 10us 计一次数，作为时间分辨率
    count++;
    if (count > 3000) break; // 上限保护，防死循环
}
uint16 distance = (uint16)(count * 0.25); // 实测校准系数 → cm
```

实测 **100cm 内平均误差 < 5cm**，驱动稳定运行，成功化解了"应用测距"与"协议栈通信"的资源冲突。

### 2. 自定义紧凑 ZigBee 应用层协议 + 网关 JSON 重组
ZigBee 单帧载荷有限，直接发 JSON 浪费带宽。终端节点用 `sprintf` 把温湿度拆成十位/个位，拼成紧凑字符串 **`"TT HH DDD"`**（如 `"25 60 120"`），串口直接可见、易于调试：

```c
sprintf(strTemp, "%d%d %d%d %d", wendu_shi, wendu_ge, shidu_shi, shidu_ge, dist_val);
AF_DataRequest(&SampleApp_P2P_DstAddr, ...);   // P2P 发给协调器 (0x0000)
```

协调器收到后在回调里重组为标准 JSON，再交给网关：

```c
sprintf(jsonBuf, "{\"t\":%c%c,\"h\":%c%c,\"d\":%s}",
        pkt->cmd.Data[0], pkt->cmd.Data[1],     // 温度
        pkt->cmd.Data[3], pkt->cmd.Data[4],     // 湿度
        &pkt->cmd.Data[6]);                     // 距离
HalUARTWrite(0, (uint8 *)jsonBuf, strlen(jsonBuf)); // → HC-25
```

### 3. HC-25 硬件级 MQTT 客户端，串口透传即上云
选型时对比过 ESP8266 —— 纯 AT 指令只能建 TCP 连接，MQTT 报文封装要自己在单片机端手写。**HC-25 内部直接集成了 MQTT 协议栈**，几条 AT 指令配好 broker，之后串口发什么它就自动打包成 MQTT 报文发什么：

```
AT+WSTA=YOUR_WIFI_NAME,YOUR_WIFI_PASSWORD   # 连接 WiFi
AT+SOCK=MQTT,broker.emqx.io,1883           # 配置 MQTT broker
AT+MQTTPUBTOPIC=test1                       # 指定发布主题
```

这使得下位机代码极其精简，CC2530 只需专注数据采集。

### 4. Django + Channels + WebSocket 全双工毫秒级推送
传统的 HTTP 短轮询延迟高、浪费资源。后端引入 **Django Channels**，运行模式从 WSGI 升级为 ASGI，同时处理 HTTP 接口和 WebSocket 长连接：

- MQTT 消息到达 → 入库 → 通过 `channel_layer.group_send` 广播到 `sensor_group`
- Web 大屏通过 `ws://.../wstest/` 长连接，`onmessage` 直接驱动 ECharts 仪表盘指针跳动，**无需手动刷新，多客户端并发推送**

### 5. 脏数据过滤，云端健壮性设计
无线环境存在乱码、心跳包、故障包等干扰。后端 `mqtt.py` 在入库前严格过滤 —— **只接受同时包含 `t` 和 `h` 字段的 JSON**，其他（如 `{"msg":"hello"}`、`{"error":1}`）一律丢弃并打日志，保证入库数据纯净，实测压力测试下系统零崩溃。

### 6. 多端可视化 + 可视化状态反馈
- **Web 大屏**：三个 ECharts gauge 仪表盘实时监控温度 / 湿度 / 距离，并显示连接状态；
- **微信小程序**：卡片式 UI 实时展示三项数据，`ec-canvas` 渲染 ECharts 历史折线图，支持点击图例隐藏/显示曲线（如只看温度变化）；
- 距离接近时以颜色警示（绿 → 橙 → 红），符合倒车雷达的视觉预警逻辑。

## 🏗️ 系统架构

采用物联网经典三层架构，结合边缘计算理念，形成"端-边-云-用"闭环：

```
┌──────────────────────────────────────────────────────────────┐
│  应用层  ① Web 监控大屏（ECharts 仪表盘, WebSocket 实时推送）     │
│          ② 微信小程序（实时卡片 + 历史折线图, HTTP 接口轮询）     │
└───────────────────────────┬──────────────────────────────────┘
                            │
┌───────────────────────────▼──────────────────────────────────┐
│  平台层   Django 云平台（ASGI）                                 │
│           paho-mqtt 订阅 test1 → MySQL 持久化                 │
│           → Channels group_send → WebSocket 广播             │
└───────────────────────────┬──────────────────────────────────┘
                            │  MQTT over TCP/IP（公网/局域网）
┌───────────────────────────▼──────────────────────────────────┐
│  网络层   协调器 Coordinator（CC2530）                          │
│           接收 ZigBee 数据包 → 重组 JSON → UART → HC-25        │
│           （HC-25 内置 MQTT 客户端，串口透传自动上云）            │
└───────────────────────────┬──────────────────────────────────┘
                            │  ZigBee（IEEE 802.15.4, P2P）
┌───────────────────────────▼──────────────────────────────────┐
│  感知层   终端节点 End Device（CC2530，车尾）                    │
│           HC-SR04 超声波测距（P0.6 TRIG / P0.5 ECHO）           │
│           DHT11 温湿度（P0.7 DATA）                            │
└──────────────────────────────────────────────────────────────┘
```

## 🔗 数据链路与协议设计

| 环节 | 数据格式 | 说明 |
|------|---------|------|
| 终端节点 → 协调器 | `"25 60 120"` | ZigBee 无线，紧凑字符串省带宽 |
| 协调器 → HC-25 → MQTT | `{"t":25,"h":60,"d":120}` | 网关重组 JSON，MQTT 发布 |
| MQTT → Django | `{"t":25,"h":60,"d":120}` | 订阅 `test1`，过滤后入库 |
| Django → Web 大屏 | `{"temp":25,"hum":60,"dist":120}` | WebSocket 推送 |
| 小程序 ← Django | `getdata/` `get_history/` | HTTP 接口，最近 10 条历史 |

## 🔧 硬件清单与接线

| 器件 | 型号 | 用途 |
|------|------|------|
| 核心控制器 | TI CC2530（8051 内核 + 2.4GHz ZigBee 射频） | 终端节点 / 协调器 |
| 距离传感器 | HC-SR04 超声波测距模块 | 探测 2cm - 400cm 障碍物 |
| 温湿度传感器 | DHT11（单总线） | 采集车内温度 / 湿度 |
| 网关 | HC-25 WiFi 串口透传模块 | 内置 MQTT 客户端，透传上云 |

**接线（终端节点）**：`HC-SR04 TRIG → P0.6`，`ECHO → P0.5`，`DHT11 DATA → P0.7`

**接线（协调器）**：UART0 `TX → P0.2`，`RX → P0.3` 接 HC-25

## 📁 项目结构

```
ZigBee-Car-Distance-Cabin-Env-Monitoring/
├── django-backend/              # Django 云平台后端
│   ├── text1/                   # 项目配置（settings / asgi / routing / urls）
│   └── f1app/                   # 业务应用
│       ├── mqtt.py              #   MQTT 订阅 + 脏数据过滤 + 广播
│       ├── consumers.py         #   WebSocket Consumer
│       ├── models.py            #   sensor_data 数据模型
│       ├── views.py             #   getdata / get_history 接口
│       ├── templates/index.html #   Web 大屏（ECharts + WebSocket）
│       └── static/              #   echarts.js
├── wechat-miniprogram/          # 微信小程序（首页页面）
│   └── index/                   # index.js / wxml / wxss / json
├── zigbee-hardware/             # ZigBee 下位机（IAR + Z-Stack）
│   ├── Source/                  # SampleApp / DHT11 / HCSR04 / OSAL
│   ├── CC2530DB/                # IAR 工程文件（.ewp/.eww）+ SampleAppHw
│   └── wifi-module-setup.txt    # HC-25 AT 指令配置
├── requirements.txt             # Python 依赖
└── README.md
```

## 🚀 快速开始

### 硬件部分（ZigBee 下位机）

1. 安装 **IAR Embedded Workbench for 8051**（建议 8.x 以上）；
2. 准备 **TI Z-Stack**（CC2530DB，项目通过相对路径引用官方 `Components/` 与 `Tools/` 目录）；
3. 用 IAR 打开 `zigbee-hardware/CC2530DB/SampleApp.eww`：
   - 编译烧录 **CoordinatorEB** 到协调器节点（接 HC-25）；
   - 编译烧录 **EndDeviceEB** 到终端节点（接 HC-SR04 + DHT11）；
4. 按上文接线，按 `wifi-module-setup.txt` 配置 HC-25 的 WiFi / MQTT。

### 后端部分（Django 云平台）

```bash
cd django-backend
python -m venv venv && source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt

# 1. 配置 MySQL（settings.py 中填你的密码）
#    并创建数据库，名称默认 iot-test
# 2. 建表
python manage.py makemigrations f1app
python manage.py migrate

# 3. 启动（Daphne，ASGI 模式，同时支持 HTTP + WebSocket）
daphne -b 0.0.0.0 -p 8000 text1.asgi:application
```

> MQTT Broker 默认使用公共服务器 `broker.emqx.io`（主题 `test1`），可在 `settings.py` 的 `MQTT_SERVER / MQTT_TOPIC` 处改为自建的 Mosquitto / EMQX。

### 小程序部分

1. 用 **微信开发者工具** 导入 `wechat-miniprogram/`，并补全小程序工程骨架（`app.js` / `app.json` 等）与 **ec-canvas** 组件目录（ECharts 官方微信版）；
2. 将 `index.js` 中的 `YOUR_SERVER_IP` 改成后端服务器地址；
3. 在开发者工具中勾选"不校验合法域名"，即可在手机预览实时数据。

## 📊 实测效果

- 超声波测距：100cm 范围内平均误差 **< 5cm**，最大误差 < 8cm，数据稳定；
- 数据刷新：终端节点约 **1 秒/次** 上报，ZigBee 入网约 3 秒，MQTT 报文完整无丢包；
- WebSocket：PC 端仪表盘在传感器遮挡变化的 **1 秒内** 指针响应，连续运行 1 小时连接不中断；
- 脏数据压力测试：注入 `{"msg":"hello"}` 等垃圾包，后端正常过滤、零崩溃、数据库无污染；
- 多端同步：PC 网页与微信小程序数据变化几乎完全同步。

## 👤 关于

作者：**Amoption** · 独立开发的个人物联网全栈项目

技术栈：`ZigBee` · `Z-Stack` · `CC2530` · `MQTT` · `Django` · `Django Channels` · `WebSocket` · `MySQL` · `微信小程序` · `ECharts`

> 说明：仓库内代码为个人开发原版，保留了调试日志与过程性注释；硬件工程需要自行准备 IAR + Z-Stack 环境方可编译。
