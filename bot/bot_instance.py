import os
from dotenv import load_dotenv
from telebot import TeleBot

load_dotenv()  # .env fayldan BOT_TOKEN va boshqa sozlamalarni yuklaydi

TOKEN = os.getenv("BOT_TOKEN")
if not TOKEN:
    raise ValueError("BOT_TOKEN environment variable is missing!")

bot = TeleBot(TOKEN)

# ===============================
# OPTIONAL: BOT CONFIG
# ===============================
# polling interval & timeout
BOT_POLLING_TIMEOUT = int(os.getenv("BOT_POLLING_TIMEOUT", 20))
