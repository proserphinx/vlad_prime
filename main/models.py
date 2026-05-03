from django.db import models


class Image(models.Model):
    title = models.CharField(max_length=255)
    image = models.ImageField(upload_to='images/')
    telegram_file_id = models.CharField(max_length=255, blank=True, default='') 
    file_size = models.IntegerField(null=True, blank=True)
    file_hash = models.CharField(max_length=255, blank=True, default='') 

    def __str__(self):
        return self.title
    
class Gif(models.Model):
    title = models.CharField(max_length=255)
    gif = models.FileField(upload_to='gif/')

    def __str__(self):
        return f"{self.title} : {self.gif}"
    
class Wallpaper(models.Model):
    title = models.CharField(max_length=255)
    url = models.FileField(upload_to='wallpaper/')
    
    def __str__(self):
        return self.title
    
    def is_video(self):
        if self.url and self.url.name.lower().endswith('.mp4'):
            return True
        return False