from sqlalchemy.orm import Session
from db.models.product import Category
from typing import List, Optional

class CategoryService:
    @staticmethod
    def get_all_categories(db: Session) -> List[Category]:
        return db.query(Category).order_by(Category.name).all()

    @staticmethod
    def get_category_by_id(db: Session, category_id: int) -> Optional[Category]:
        return db.query(Category).filter(Category.id == category_id).first()

    @staticmethod
    def create_category(db: Session, name: str) -> Category:
        category = Category(name=name)
        db.add(category)
        db.commit()
        db.refresh(category)
        return category

    @staticmethod
    def update_category(db: Session, category_id: int, new_name: str) -> Optional[Category]:
        category = db.query(Category).filter(Category.id == category_id).first()
        if category:
            category.name = new_name
            db.commit()
            db.refresh(category)
        return category

    @staticmethod
    def delete_category(db: Session, category_id: int) -> bool:
        category = db.query(Category).filter(Category.id == category_id).first()
        if category:
            db.delete(category)  # product_categories dagi bog‘lanishlar cascade orqali o‘chadi
            db.commit()
            return True
        return False