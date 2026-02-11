from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, ForeignKey, Enum as SQLEnum
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from db.session import Base
import enum

class UnitType(str, enum.Enum):
    DONA = "dona"
    LITR = "litr"
    METR = "metr"
    KILOGRAM = "kg"
    QOP = "qop"
    BOSHQA = "boshqa"

class Product(Base):
    __tablename__ = "products"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(200), nullable=False)
    sell_price = Column(Float, nullable=False)
    cost_price = Column(Float, nullable=True)
    quantity = Column(Integer, default=0)
    unit = Column(SQLEnum(UnitType), default=UnitType.DONA, nullable=False)
    warn_count = Column(Integer, default=10)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    barcodes = relationship("Barcode", back_populates="product", cascade="all, delete-orphan")
    categories = relationship("Category", secondary="product_categories", back_populates="products")

class Category(Base):
    __tablename__ = "categories"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False, unique=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    products = relationship("Product", secondary="product_categories", back_populates="categories")

class ProductCategory(Base):
    __tablename__ = "product_categories"
    
    id = Column(Integer, primary_key=True, index=True)
    product_id = Column(Integer, ForeignKey("products.id", ondelete="CASCADE"))
    category_id = Column(Integer, ForeignKey("categories.id", ondelete="CASCADE"))