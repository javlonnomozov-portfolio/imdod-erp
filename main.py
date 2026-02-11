import telebot
from config import config
from db.session import engine, Base
from db.models import User, Product, Category, ProductCategory, Barcode
from bot.handlers.start_handler import setup_start_handler
from bot.handlers.admin_handler import setup_admin_handler
from bot.handlers.category_handler import setup_category_handler
from bot.handlers.help_handler import setup_help_handler
from bot.handlers.product_handler import setup_product_handler

# Database jadvallarini yaratish
Base.metadata.create_all(bind=engine)

bot = telebot.TeleBot(config.BOT_TOKEN)

# Handlerlarni sozlash
setup_start_handler(bot)
setup_admin_handler(bot)
setup_category_handler(bot)
setup_help_handler(bot)
setup_product_handler(bot)


@bot.message_handler(func=lambda message: True)
def handle_all_messages(message):
    """Boshqa barcha xabarlar uchun (mavjud handlerlarga tushmaganlar)"""
    if not message.text.startswith('/') and not message.text.startswith('$'):
        bot.send_message(
            message.chat.id, "🤖 Iltimos, menyudan bir bo‘limni tanlang.")


if __name__ == "__main__":
    print("✅ Bot ishga tushdi...")
    bot.polling(none_stop=True)
