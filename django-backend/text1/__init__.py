"""
import os
import django
from django.conf import settings
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'text1.settings')
django.setup()
这一段是老师加的，解决数据库的初始化顺序冲突的问题，但是我自己在文件
manage.py下if __name__ == '__main__':后面
添加了
    # 1. 先告诉 Django 配置文件在哪里 (这就解决了 ImproperlyConfigured 报错)
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'text1.settings')
    import django
    django.setup()
    #自己新增
    成功解决了问题，所以这一段暂时保留
"""
