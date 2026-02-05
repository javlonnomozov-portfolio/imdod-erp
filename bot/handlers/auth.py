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
    _registration_sessions[tg_id] = {"step": "username"}
    bot.send_message(tg_id, "Salom! Ro‘yxatdan o‘tish uchun avvalo username kiriting:")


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
        if step == "username":
            # Tekshiramiz username band emasligini
            existing = db.query(User).filter(User.username == text.lower()).first()
            if existing:
                bot.send_message(tg_id, f"Username '{text}' band. Boshqa username kiriting:")
                return
            session_data["username"] = text
            session_data["step"] = "password"
            bot.send_message(tg_id, "Yaxshi! Endi parol kiriting:")
            return

        elif step == "password":
            password = text
            username = session_data["username"]

            # Foydalanuvchi yaratish
            user = User(id=tg_id, username=username)
            user.set_password(password)
            db.add(user)

            # Tugatish
            bot.send_message(
                tg_id,
                f"✅ Ro‘yxatdan o‘tdingiz!\n"
                f"Web login uchun link: {WEB_LOGIN_URL}\n"
                f"Username: {username}"
            )

            # Telegramda parolni saqlamaymiz!
            _registration_sessions.pop(tg_id)
