from telebot import types
from bot.bot_instance import bot
from db import get_session
from models import User

# User registration memory
# Key = telegram_user_id, value = dict(step, temp_data)
_registration_sessions = {}

# Web login link (foydalanuvchi shu orqali saytga kiradi)
WEB_LOGIN_URL = "http://localhost:5000/login"


# ===============================
# /start yoki /register
# ===============================
@bot.message_handler(commands=["start", "register"])
def start_register(message):
    tg_id = message.from_user.id
    
    with get_session() as db:
        # 1. Bazadan foydalanuvchini izlaymiz
        existing_user = db.query(User).filter(User.id == tg_id).first()
        
        if existing_user:
            # Agar foydalanuvchi allaqachon mavjud bo'lsa
            bot.send_message(
                tg_id, 
                f"Siz allaqachon ro'yxatdan o'tgansiz!\n"
                f"Username: {existing_user.username}\n"
                f"Login qilish uchun: {WEB_LOGIN_URL}"
            )
            return

# ===============================
# Registration step handler
# ===============================
@bot.message_handler(func=lambda m: m.from_user.id in _registration_sessions)
def registration_steps(message):
    tg_id = message.from_user.id
    session_data = _registration_sessions[tg_id]
    step = session_data["step"]
    text = message.text.strip()

    with get_session() as db:
        # 1. USERNAME QABUL QILISH
        if step == "username":
            existing = db.query(User).filter(User.username == text.lower()).first()
            if existing:
                bot.send_message(tg_id, f"❌ Username '{text}' band. Boshqasini kiriting:")
                return
            
            session_data["username"] = text
            session_data["step"] = "password"
            bot.send_message(tg_id, "🔐 Endi parol kiriting (xavfsizlik uchun xabaringiz o'chiriladi):")
            return

        # 2. PAROL QABUL QILISH
        elif step == "password":
            # Foydalanuvchi yozgan parolni darhol o'chirish
            try:
                bot.delete_message(message.chat.id, message.message_id)
            except Exception:
                pass # Agar botda o'chirish huquqi bo'lmasa xato bermasligi uchun

            session_data["temp_password"] = text
            session_data["step"] = "confirm_password"
            bot.send_message(tg_id, "🔄 Tasdiqlash uchun parolni qayta kiriting:")
            return

        # 3. PAROLNI TASDIQLASH
        elif step == "confirm_password":
            # Tasdiqlash xabarini ham o'chirish
            try:
                bot.delete_message(message.chat.id, message.message_id)
            except Exception:
                pass

            if text != session_data["temp_password"]:
                session_data["step"] = "password" # Qayta boshidan so'rash
                bot.send_message(tg_id, "⚠️ Parollar mos kelmadi! Iltimos, qaytadan parol kiriting:")
                return

            # Hamma ma'lumot to'g'ri bo'lsa bazaga saqlash
            username = session_data["username"]
            password = text

            try:
                admin_exists = db.query(User.id).filter(
                User.role == 'admin'
                ).first()
                role = 'admin' if not admin_exists else 'user'
                
                user = User(id=tg_id, username=username)
                # user = User(id=tg_id, username=username, role=role)

                user.set_password(password)
                db.add(user)
                db.commit() # Ma'lumotlarni saqlash

                bot.send_message(
                    tg_id,
                    f"✅ Tabriklaymiz! Ro‘yxatdan muvaffaqiyatli o‘tdingiz.\n"
                    f"Username: {username}\n"
                    f"Web login: {WEB_LOGIN_URL}"
                )
            except Exception as e:
                db.rollback()
                bot.send_message(tg_id, "❌ Xatolik yuz berdi. Iltimos keyinroq urinib ko'ring.")
            finally:
                _registration_sessions.pop(tg_id, None)