from telebot import *
import os
import logging
from django.core.files.base import ContentFile
from django.utils import autoreload
from django.core.management.base import BaseCommand
from django.conf import settings
from main.models import Image, Gif, Wallpaper
import hashlib
from dotenv import load_dotenv

logger = logging.getLogger(__name__)


load_dotenv()

TOKEN = os.getenv("BOT_TOKEN")

bot = TeleBot(TOKEN, parse_mode=None)
apihelper.CONNECT_TIMEOUT = 60
apihelper.READ_TIMEOUT = 60

bot_images_url = os.path.join(settings.MEDIA_ROOT, 'bot')
menu_image = os.path.join(bot_images_url, 'menu.jpg')

@bot.message_handler(commands=['start'])
def welcome(message):
    chat_id = message.chat.id
    bot.send_message(chat_id, "Привет пришли фото я попробую его сохранить")

@bot.message_handler(content_types=['animation'])
def save_gif(message):
    bot.send_message(message.chat.id, "Вижу")
    try:
        gif_id = message.animation.file_id
        file_info =  bot.get_file(gif_id)
        downloaded_image =  bot.download_file(file_info.file_path)

        file_hash = hashlib.md5(downloaded_image).hexdigest()
        
        unique_check = Image.objects.filter(file_hash=file_hash).exists()
        logger.debug("Recieved photo with hash %s", file_hash)
        if unique_check:
            bot.send_message(message.chat.id, 'Такая гифка уже есть! Пришли другую')
            return
        else:
            file_info = bot.get_file(gif_id)
            downloaded_gif = bot.download_file(file_info.file_path)
            filename = f"tg_gif_{gif_id}.mp4"
            Image.objects.create(title=filename, image=ContentFile(downloaded_gif, filename), telegram_file_id=gif_id, file_hash=file_hash, file_size=message.animation.file_size)
            logger.info("GIF was created in data base, title: %s, telegram_file_id: %s", filename, gif_id)
            bot.send_message(message.chat.id, "Гифка сохранена!")
    except Exception as e:
        logger.warning(f"Ошибка: {e}")
        bot.send_message(message.chat.id, f'Гифка не сохранена!\n {e}')

@bot.message_handler(content_types=['photo', 'document'])
def save_photo(message):
    try:
        photo_id = message.photo[-1].file_id
        file_info =  bot.get_file(photo_id)
        downloaded_image =  bot.download_file(file_info.file_path)

        file_hash = hashlib.md5(downloaded_image).hexdigest()
        unique_check = Image.objects.filter(file_hash=file_hash).exists()

        logger.debug("Recieved photo with hash: %s", file_hash)
        if unique_check:
            logger.debug("Photo saving for unique_id %s has been canceled!", file_hash)
            bot.send_message(message.chat.id, 'Такая картинка уже есть! Пришли другую')
            return
        else:   
            filename = f"tg_photo_{photo_id}.jpg"
            image = Image.objects.create(title=filename, image=ContentFile(downloaded_image, filename), telegram_file_id=photo_id, 
                                         file_size=message.photo[-1].file_size,
                                         file_hash=file_hash)
            logger.info("Image was created in data base, title: %s, telegram_file_id: %s", filename, photo_id)
            bot.send_message(message.chat.id, "Фото сохранено!")
    except Exception as e:
        logger.warning(f"Ошибка: {e}")
        bot.send_message(message.chat.id, f"Фото не сохранено!\n {e}")



@bot.message_handler(commands=['menu'])
def menu(message):
    chat_id = message.chat.id

    markup = types.InlineKeyboardMarkup()
    btn1 = types.InlineKeyboardButton('Гифки', callback_data='gifs')
    btn2 = types.InlineKeyboardButton('Видео', callback_data='video_link')
    btn3 = types.InlineKeyboardButton('Картинки', callback_data='images')
    btn4 = types.InlineKeyboardButton('Обои', callback_data='wallpaper')

    markup.add(btn1, btn2, btn3, btn4)
    with open(menu_image, 'rb') as photo:
        bot.send_photo(chat_id, photo, "Привет, это меню.\n\nТут ты можешь изменять медиаконтент, который видишь на сайте. Чтобы увидеть изменение, просто обнови сайт.\n",
                    reply_markup=markup)

@bot.callback_query_handler(func=lambda call: call.data == 'wallpaper')
def wallpaper_change(call):
    chat_id = call.message.chat.id
    msg = bot.send_message(chat_id, text="Отправь картинку, которая будет стоять в качестве обоев")
    bot.register_next_step_handler(msg, save_wallpaper)

def save_wallpaper(message):
    if message.content_type not in ['document', 'video']:
        bot.reply_to(message, "Отправь картинку без сжатия. Иначе зачем?)")
        return
    else:
        try:
            if message.content_type == 'document':
                file_id = message.document.file_id
                ext = "." + message.document.file_name.split('.')[-1] if message.document.file_name else ".jpg"
            elif message.content_type == 'video':
                file_id = message.video.file_id
                ext = ".mp4"
                
            file_info =  bot.get_file(file_id)
            downloaded_wallpaper =  bot.download_file(file_info.file_path)

            if downloaded_wallpaper:
                filename = f"wallpaper{ext}"

                file, created = Wallpaper.objects.get_or_create(title="wallpaper")
                logger.debug(f"Founded wallpaper: {file}")

                file.url.save(content=ContentFile(downloaded_wallpaper, filename), name=filename, save=True)
                logger.info("Wallpaper url was changed in database")

                bot.send_message(message.chat.id, "Обои изменены!")
        except Exception as e:
            logger.warning(f"Ошибка: {e}")
            bot.send_message(message.chat.id, f"Не удалось изменить обои.\n {e}")

@bot.callback_query_handler(func=lambda call: call.data == 'gifs')
def gifs_process(call):
    markup = types.InlineKeyboardMarkup()
    btn1 = types.InlineKeyboardButton(text="1", callback_data='pos1')
    btn2 = types.InlineKeyboardButton(text="2", callback_data='pos2')
    btn3 = types.InlineKeyboardButton(text="3", callback_data='pos3')
    btn4 = types.InlineKeyboardButton(text="4", callback_data='pos4')
    markup.add(btn1, btn2, btn3, btn4)

    bot.answer_callback_query(call.id)
    
    cha_id = call.message.chat.id

    bot.send_message(cha_id, 'Гифки грузятся...')
    try:
        gifs = Image.objects.filter(title__icontains='.mp4')
        for gif in gifs:
            file_path = gif.image.path
            try:
                with open(file_path, 'rb') as file:
                    bot.send_document(cha_id, file, reply_markup=markup)
            except Exception as e:
                logger.warning(f"Не удалось отправить гифку: {e}")
    except Exception as e:
        logger.error(f"Ошибка БД: {e}")
        bot.send_message(cha_id, 'Видимо, гифок нет :(')


@bot.callback_query_handler(func = lambda call: call.data == 'images')
def images_process(call):
    markup = types.InlineKeyboardMarkup()
    btn1 = types.InlineKeyboardButton(text='Удалить', callback_data='delete_image')
    markup.add(btn1)

    chat_id = call.message.chat.id
    bot.send_message(chat_id, text="Картинки грузятся...")
    try:
        images = Image.objects.filter(title__icontains='.jpg')
        for image in images:
            file_path = image.image.path
            try:
                with open(file_path, 'rb') as file:
                    bot.send_photo(chat_id, file, reply_markup=markup)
            except Exception as e:
                logger.warning(f"Не удалось отправить гифку: {e}")
    except Exception as e:
        logger.error(f"Ошибка БД: {e}")
        bot.send_message(chat_id, 'Видимо, картинок нет :(')

@bot.callback_query_handler(func=lambda call: call.data in ['pos1', 'pos2', 'pos3', 'pos4'])
def post_gif(call):
    bot.answer_callback_query(call.id)
    try:
        file_name = call.message.document.file_size
        logger.debug(f"Unique id for choosen gif: {file_name}")
        finded_gif_path = Image.objects.get(file_size=file_name)
        logger.debug(f"Finded gif in data base: {finded_gif_path.image}")
        target_position = Gif.objects.get(title=call.data)
        target_position.gif = finded_gif_path.image
        target_position.save()
        bot.send_message(call.message.chat.id, f'Гифка успешно перемещена в {call.data[-1]} координатную четверть!')
        logger.info(f"Gif-object had been changed: {target_position.title}")
    except Exception as e:
        bot.send_message(call.message.chat.id, f'Что-то пошло не так: {e}')
        logger.warning(f"Had exception while posting gif: {e}") 


def run_bot():
    logging.basicConfig(level=logging.DEBUG)
    bot.infinity_polling()

class Command(BaseCommand):
    def handle(self, *args, **options):
        self.stdout.write("Bot starting with autorestart...")
        autoreload.run_with_reloader(run_bot)

if __name__ == '__main__':
    bot.infinity_polling()
    print("Bot is started...")

