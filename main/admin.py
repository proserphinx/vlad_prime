from django.contrib import admin
from .models import Image, Gif, Wallpaper

# Register your models here.
admin.site.register(Image)
admin.site.register(Gif)
admin.site.register(Wallpaper)