# reset_db.py
from db.session import engine, Base
from db.models import *  # barcha modellarni import qilish

print("❌ Barcha jadvallar o‘chirilmoqda...")
Base.metadata.drop_all(bind=engine)
print("✅ Jadvallar o‘chirildi.")

print("🔄 Yangi jadvallar yaratilmoqda...")
Base.metadata.create_all(bind=engine)
print("✅ Jadvallar muvaffaqiyatli yaratildi.")