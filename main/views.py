
import os
import random
from django.conf import settings
from django.shortcuts import render
from vlad_prime.settings import MEDIA_ROOT
from main.models import Image, Gif, Wallpaper

def index(request):
    images = Image.objects.filter(title__contains='.jpg')
    half = len(images)//2

    gifs = Gif.objects.all()
    gifs_dict = {g.title: g for g in gifs}

    wallpaper = Wallpaper.objects.filter(title='wallpaper').first()
    return render(request, "index.html", {'col1_imgs': images[:half], 'col2_imgs': images[half:], 'gifs': gifs_dict, 'wallpaper': wallpaper})