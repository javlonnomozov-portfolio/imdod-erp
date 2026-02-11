from db.session import SessionLocal, engine, Base
from db.models.user import User, UserRole
from db.models.product import Product, Category
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def init_db():
    """Database ni yaratish va test ma'lumotlarni qo'shish"""
    # Jadvallarni yaratish
    Base.metadata.create_all(bind=engine)
    
    db = SessionLocal()
    
    try:
        # Test owner qo'shish (agar mavjud bo'lmasa)
        if not db.query(User).filter(User.role == UserRole.OWNER).first():
            owner = User(
                telegram_id=123456789,  # O'zingizning ID'ingizni qo'ying
                username="test_owner",
                first_name="Owner",
                last_name="Test",
                role=UserRole.OWNER
            )
            db.add(owner)
            print("✅ Test owner qo'shildi")
        
        # Test kategoriyalar qo'shish
        categories = ["Elektronika", "Kiyim", "Oziq-ovqat", "Uy jihozlari"]
        for cat_name in categories:
            if not db.query(Category).filter(Category.name == cat_name).first():
                category = Category(name=cat_name)
                db.add(category)
        
        db.commit()
        print("✅ Database muvaffaqiyatli yaratildi va to'ldirildi")
        
    except Exception as e:
        print(f"❌ Xatolik: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    init_db()