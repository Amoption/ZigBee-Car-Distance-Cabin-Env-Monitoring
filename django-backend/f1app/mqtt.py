from f1app.models import sensor_data
import paho.mqtt.client as mqtt
from channels.layers import get_channel_layer
from asgiref.sync import async_to_sync
import text1.settings as settings
import json


def on_connect(mqtt_client, userdata, flags, rc):
    if rc == 0:
        print("connect: 连接成功！")
        mqtt_client.subscribe('test1')
    else:
        print('not connect: 连接失败，错误码', rc)


def on_message(client, userdata, msg):
    print(f"收到MQTT数据: {msg.payload}")
    try:
        payload = json.loads(msg.payload)

        # 🛡️【关键修改】数据过滤器
        # 只有当数据里包含 't' (温度) 和 'h' (湿度) 时，才执行后面的操作
        # 这样就能把 {"msg": "hello"} 这种垃圾数据挡在门外
        if 't' in payload and 'h' in payload:

            temp = payload.get('t')
            hum = payload.get('h')
            # 距离如果没发，默认为 0
            dist = payload.get('d', 0)

            # 1. 存入数据库
            sensor_data.objects.create(temperature=temp, humidity=hum, distance=dist)
            print(f"✅ 有效数据入库: T={temp}, H={hum}, D={dist}")

            # 2. 广播给 WebSocket
            channel_layer = get_channel_layer()
            async_to_sync(channel_layer.group_send)(
                "sensor_group",
                {
                    "type": "mqtt.message",
                    "message": {
                        "temp": temp,
                        "hum": hum,
                        "dist": dist,
                    }
                }
            )
        else:
            print("⚠️ 忽略无效数据 (心跳包或非传感器数据)")

    except Exception as e:
        print("数据处理出错:", e)

client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION1)
client.on_connect = on_connect
client.on_message = on_message
client.username_pw_set(settings.MQTT_USER, settings.MQTT_PASSWORD)
client.connect(host=settings.MQTT_SERVER, port=settings.MQTT_PORT, keepalive=settings.MQTT_KEEPALIVE)