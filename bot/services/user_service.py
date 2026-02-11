from sqlalchemy.orm import Session
from db.models.user import User, UserRole
from typing import Optional, List, Tuple

class UserService:
    @staticmethod
    def get_or_create_user(db: Session, telegram_id: int, username: str, 
                          first_name: str, last_name: str = None) -> Tuple[User, bool]:
        """Foydalanuvchini olish yoki yaratish.
        Qaytaradi: (User, created) — created=True agar yangi bo'lsa"""
        user = db.query(User).filter(User.telegram_id == telegram_id).first()
        created = False
        
        if not user:
            # Birinchi foydalanuvchi -> owner, keyingilari -> seller
            is_first_user = db.query(User).count() == 0
            role = UserRole.OWNER if is_first_user else UserRole.SELLER
            
            user = User(
                telegram_id=telegram_id,
                username=username,
                first_name=first_name,
                last_name=last_name,
                role=role
            )
            db.add(user)
            db.commit()
            db.refresh(user)
            created = True
        
        return user, created
    
    @staticmethod
    def get_user_by_telegram_id(db: Session, telegram_id: int) -> Optional[User]:
        return db.query(User).filter(User.telegram_id == telegram_id).first()
    
    @staticmethod
    def change_user_role(db: Session, telegram_id: int, new_role: UserRole) -> Optional[User]:
        user = db.query(User).filter(User.telegram_id == telegram_id).first()
        if user:
            user.role = new_role
            db.commit()
            db.refresh(user)
        return user
    
    @staticmethod
    def get_all_users(db: Session) -> List[User]:
        return db.query(User).filter(User.is_active == True).all()
    
    @staticmethod
    def get_sellers(db: Session) -> List[User]:
        return db.query(User).filter(
            User.role == UserRole.SELLER,
            User.is_active == True
        ).all()
    
    @staticmethod
    def get_owners(db: Session) -> List[User]:
        return db.query(User).filter(
            User.role == UserRole.OWNER,
            User.is_active == True
        ).all()