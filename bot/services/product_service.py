from sqlalchemy.orm import Session
from db.models.product import Product
from typing import List, Optional

class ProductService:
    @staticmethod
    def create_product(db: Session, name: str, sell_price: float, 
                       cost_price: float = None, quantity: int = 0, 
                       warn_count: int = 10) -> Product:
        product = Product(
            name=name,
            sell_price=sell_price,
            cost_price=cost_price,
            quantity=quantity,
            warn_count=warn_count
        )
        db.add(product)
        db.commit()
        db.refresh(product)
        return product
    
    @staticmethod
    def get_product_by_id(db: Session, product_id: int) -> Optional[Product]:
        return db.query(Product).filter(Product.id == product_id).first()
    
    @staticmethod
    def get_all_products(db: Session, skip: int = 0, limit: int = 100) -> List[Product]:
        return db.query(Product).filter(Product.is_active == True)\
            .offset(skip).limit(limit).all()
    
    @staticmethod
    def update_product_quantity(db: Session, product_id: int, 
                               quantity_change: int) -> Optional[Product]:
        product = db.query(Product).filter(Product.id == product_id).first()
        if product:
            product.quantity += quantity_change
            db.commit()
            db.refresh(product)
        return product
    
    @staticmethod
    def get_low_stock_products(db: Session) -> List[Product]:
        """Zaxirasi kamayib qolgan mahsulotlar"""
        return db.query(Product).filter(
            Product.quantity <= Product.warn_count,
            Product.is_active == True
        ).all()