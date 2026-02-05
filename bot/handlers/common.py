# Minimal /start va /help handler placeholder

from bot.bot_instance import bot
from telebot import types

@bot.message_handler(commands=["help"])
def help_handler(message):
    bot.send_message(
        message.chat.id,
        "Bu hozircha yordam bo‘limi.\n"
        "/start - Menu\n"
        "/register - Ro‘yxatdan o‘tish"
    )
