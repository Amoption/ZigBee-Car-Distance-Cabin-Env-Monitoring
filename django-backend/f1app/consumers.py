import json
from channels.generic.websocket import AsyncWebsocketConsumer


class DataConsumer(AsyncWebsocketConsumer):
    # 1. 当网页尝试连接时
    async def connect(self):
        await self.channel_layer.group_add(
            "sensor_group",
            self.channel_name
        )
        await self.accept()  # 接受连接

    # 2. 当网页断开连接时
    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(
            "sensor_group",
            self.channel_name
        )
    async def mqtt_message(self, event):
        message = event['message']
        await self.send(text_data=json.dumps({
            'message': message
        }))