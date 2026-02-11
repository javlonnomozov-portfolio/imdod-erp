from sqlalchemy.orm import Session, joinedload
from db.models.product import Product, Category, UnitType
from typing import List, Optional

class ProductService:
    
    @staticmethod
    def create_product(
        db: Session,
        name: str,
        sell_price: float,
        unit: UnitType,
        cost_price: Optional[float] = None,
        quantity: int = 0,
        warn_count: int = 10,
        category_ids: List[int] = None
    ) -> Product:
        product = Product(
            name=name,
            sell_price=sell_price,
            cost_price=cost_price,
            quantity=quantity,
            unit=unit,
            warn_count=warn_count
        )
        db.add(product)
        db.flush()  # ID olish uchun
        
        if category_ids:
            categories = db.query(Category).filter(Category.id.in_(category_ids)).all()
            product.categories = categories
        
        db.commit()
        db.refresh(product)
        return product
    
    @staticmethod
    def get_product_by_id(db: Session, product_id: int) -> Optional[Product]:
        return db.query(Product).options(joinedload(Product.categories)).filter(
            Product.id == product_id, Product.is_active == True
        ).first()
    
    @staticmethod
    def get_all_products(db: Session, skip: int = 0, limit: int = 50) -> List[Product]:
        return db.query(Product).options(joinedload(Product.categories)).filter(
            Product.is_active == True
        ).order_by(Product.name).offset(skip).limit(limit).all()
    
    @staticmethod
    def update_product(
        db: Session,
        product_id: int,
        name: Optional[str] = None,
        sell_price: Optional[float] = None,
        cost_price: Optional[float] = None,
        quantity: Optional[int] = None,
        unit: Optional[UnitType] = None,
        warn_count: Optional[int] = None,
        category_ids: Optional[List[int]] = None,
        is_active: Optional[bool] = None
    ) -> Optional[Product]:
        product = db.query(Product).filter(Product.id == product_id).first()
        if not product:
            return None
        
        if name is not None:
            product.name = name
        if sell_price is not None:
            product.sell_price = sell_price
        if cost_price is not None:
            product.cost_price = cost_price
        if quantity is not None:
            product.quantity = quantity
        if unit is not None:
            product.unit = unit
        if warn_count is not None:
            product.warn_count = warn_count
        if is_active is not None:
            product.is_active = is_active
        
        if category_ids is not None:
            categories = db.query(Category).filter(Category.id.in_(category_ids)).all()
            product.categories = categories
        
        db.commit()
        db.refresh(product)
        return product
    
    @staticmethod
    def delete_product(db: Session, product_id: int) -> bool:
        product = db.query(Product).filter(Product.id == product_id).first()
        if product:
            # Soft delete – is_active = False
            product.is_active = False
            db.commit()
            return True
        return False
    
    @staticmethod
    def get_units() -> List[tuple]:
        """Enum qiymatlarini (label, value) ko‘rinishida qaytaradi"""
        return [(unit.value, unit.name) for unit in UnitType]