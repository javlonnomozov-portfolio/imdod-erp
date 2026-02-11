import telebot
from telebot.types import Message
from db.session import get_db
from bot.services.user_service import UserService
from db.models.user import UserRole

def setup_help_handler(bot: telebot.TeleBot):
    @bot.message_handler(commands=['help'])
    def handle_help(message: Message):
        db = next(get_db())
        user = UserService.get_user_by_telegram_id(db, message.from_user.id)
        
        if user and user.role == UserRole.OWNER:
            help_text = """👑 *Owner buyruqlari:*

• `$add_seller <user_id>` – Seller qo‘shish yoki rolini o‘zgartirish
• `$sellers` – Barcha sellerlar ro‘yxati
• `$send_message all/<user_id>` – Xabar yuborish

💡 Mahsulot va kategoriya boshqaruvi asosiy menyu orqali amalga oshiriladi."""
        else:
            help_text = """🛍 *Do‘kon boti*

Asosiy menyudan:
• Savdo boshlash – yangi savdo qilish
• Mahsulotlar – mahsulotlarni boshqarish
• Kategoriyalar – turkumlarni boshqarish

Savollar bo‘yicha owner bilan bog‘laning."""
        
        bot.send_message(message.chat.id, help_text, parse_mode="Markdown")