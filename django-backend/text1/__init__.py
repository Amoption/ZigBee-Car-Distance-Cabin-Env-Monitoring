"""
解决 ImproperlyConfigured 报错（数据库初始化顺序冲突）的排查记录：

在 manage.py 的 if __name__ == '__main__': 之后，手动设置
DJANGO_SETTINGS_MODULE 并调用 django.setup()，
即可确保 Django 在导入模型前完成初始化配置。
"""
