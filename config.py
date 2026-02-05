import os
from dotenv import load_dotenv

load_dotenv()

# ===============================
# CORE
# ===============================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

ENV = os.getenv("ENV", "development")
DEBUG = ENV == "development"

SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-key")

# ===============================
# DATABASE
# ===============================

DB_ENGINE = "postgres"


DB_USER = os.getenv("DB_USER")
print(DB_USER)
DB_PASSWORD = os.getenv("DB_PASSWORD")
print(DB_PASSWORD)
DB_NAME = os.getenv("DB_NAME")
print(DB_NAME)
DATABASE_URLS = {
    "postgres": os.getenv(
        "DATABASE_URL",
        f"postgresql+psycopg2://{DB_USER}:{DB_PASSWORD}@localhost:5432/{DB_NAME}"
    )
}

DATABASE_URL = DATABASE_URLS[DB_ENGINE]

# ===============================
# TELEGRAM
# ===============================
BOT_TOKEN = os.getenv("BOT_TOKEN")
BOT_POLLING_TIMEOUT = 20

# ===============================
# SECURITY
# ===============================
PASSWORD_MIN_LENGTH = int(os.getenv("PASSWORD_MIN_LENGTH", 6))
PASSWORD_HASH_METHOD = os.getenv("PASSWORD_HASH_METHOD","pbkdf2:sha256")

# ===============================
# SALE / CART (Savatcha)
# ===============================
CART_TTL_MINUTES = int(os.getenv("CART_TTL_MINUTES", 13))

# ===============================
# BUSINESS RULES
# ===============================
ALLOW_RECEIPT_PRINT = os.getenv("ALLOW_RECEIPT_PRINT", "false").lower() == "true"

LOW_STOCK_LIMIT_DEFAULT = int(os.getenv("LOW_STOCK_LIMIT_DEFAULT", 5))

# ===============================
# WEB
# ===============================
WEB_BASE_URL = os.getenv("WEB_BASE_URL", "http://localhost:5000")

# Login link TTL (Telegramdan beriladigan)
LOGIN_LINK_TTL_MINUTES = int(os.getenv("LOGIN_LINK_TTL_MINUTES", 10))
