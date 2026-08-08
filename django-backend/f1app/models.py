from django.db import models

# Create your models here.
from django.db import models

class sensor_data(models.Model):
    # 自动递增ID
    id = models.AutoField(primary_key=True)
    # 温度 (浮点数)
    temperature = models.FloatField(blank=True, null=True)
    # 湿度 (浮点数)
    humidity = models.FloatField(blank=True, null=True)
    # 【新增】距离字段
    distance = models.FloatField(blank=True, null=True)
    # 时间戳 (自动记录写入时间)
    created_time = models.DateTimeField(auto_now_add=True)


class latest_sensor_data(models.Model):
    id = models.AutoField(primary_key=True,auto_created=True,blank=False)
    data = models.FloatField(blank=True)


    def __str__(self):
        return f"[{self.created_time}] Temp:{self.temperature} Hum:{self.humidity} Dist:{self.distance}"
