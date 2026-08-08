from django.shortcuts import render
from django.http import JsonResponse
from django.http import HttpResponse
from f1app.models import sensor_data
import json

def index(request):
    return render(request, 'index.html')


def getdata(request):
    if request.method == 'GET':
        try:
            # 获取最新一条数据
            last = sensor_data.objects.last()

            if last:
                # 🛡️ 安全获取数据，防止 None 导致的报错
                # 如果某个字段是 None，就给它赋值为 0
                t = last.temperature if last.temperature is not None else 0
                h = last.humidity if last.humidity is not None else 0
                d = last.distance if last.distance is not None else 0

                time_str = last.created_time.strftime("%Y-%m-%d %H:%M:%S")

                return JsonResponse({
                    'code': 200,
                    'data': {
                        'temperature': t,
                        'humidity': h,
                        'distance': d,
                        'time': time_str
                    }
                })
            else:
                # 数据库是空的
                return JsonResponse({'code': 404, 'msg': '数据库暂无数据'})

        except Exception as e:
            # 打印详细错误到终端，方便调试
            print("Getdata Error:", e)
            return JsonResponse({'code': 500, 'msg': str(e)})
#new
        # 获取历史数据用于画图
def get_history(request):
            try:
                # 取最近的 10 条数据，按时间倒序取，然后再反转回来（变成按时间正序）
                # 这样图表才是从左到右随时间走的
                recent_data = sensor_data.objects.order_by('-created_time')[:10]
                recent_data = reversed(list(recent_data))

                times = []
                temps = []
                hums = []
                dists = []

                for item in recent_data:
                    # 只取时:分:秒，太长了图表放不下
                    times.append(item.created_time.strftime("%H:%M:%S"))
                    temps.append(item.temperature)
                    hums.append(item.humidity)
                    dists.append(item.distance)

                return JsonResponse({
                    'code': 200,
                    'data': {
                        'categories': times,
                        'temp': temps,
                        'hum': hums,
                        'dist': dists
                    }
                })
            except Exception as e:
                return JsonResponse({'code': 500, 'msg': str(e)})
#new


        #{"t":17,"h":42,"d":52}{"t":17,"h":42,"d":89}{"t":17,"h":42,"d":51}


        #data = sensor_data.objects.get(id=1)