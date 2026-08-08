import os
from django.core.asgi import get_asgi_application
from channels.routing import ProtocolTypeRouter, URLRouter

from text1 import routing 

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'text1.settings')

django_asgi_app = get_asgi_application()

application = ProtocolTypeRouter({
    # http请求走 Django 原生处理
    "http": django_asgi_app,
    
    # websocket请求走 routing.py 里的配置
    "websocket": URLRouter(routing.websocket_urlpatterns),
})