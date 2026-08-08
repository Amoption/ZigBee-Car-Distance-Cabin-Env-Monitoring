from django.urls import re_path
from f1app import consumers

websocket_urlpatterns = [
    re_path(r"^wstest/?$", consumers.DataConsumer.as_asgi()),
]