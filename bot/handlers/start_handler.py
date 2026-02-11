import telebot
from telebot.types import Message, ReplyKeyboardMarkup, KeyboardButton
from db.session import get_db
from bot.services.user_service import UserService
from bot.notifications import send_group_notification
from db.models.user import UserRole

def setup_start_handler(bot: telebot.TeleBot):
    @bot.message_handler(commands=['start'])
    def handle_start(message: Message):
        db = next(get_db())
        
        user, created = UserService.get_or_create_user(
            db=db,
            telegram_id=message.from_user.id,
            username=message.from_user.username,
            first_name=message.from_user.first_name,
            last_name=message.from_user.last_name
        )
        
        # Faqat birinchi owner qo‘shilganda notification
        if created and user.role == UserRole.OWNER:
            notification_text = f"🎉 Yangi OWNER qo'shildi: @{user.username}"
            send_group_notification(bot, notification_text)
        
        # Asosiy menyu tugmalari
        markup = ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
        markup.add(
            KeyboardButton("🛒 Savdo boshlash"),
            KeyboardButton("📦 Mahsulotlar"),
            KeyboardButton("📁 Kategoriyalar")
        )
        
        welcome_text = f"👋 Assalomu alaykum, {user.first_name}!\n\nQuyidagi bo‘limlardan birini tanlang:"
        bot.send_message(message.chat.id, welcome_text, reply_markup=markup)