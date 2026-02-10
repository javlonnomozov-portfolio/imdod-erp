from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import String, Integer, Float
from db import Base


class Product(Base):
    __tablename__ = "products"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    buy_price: Mapped[float] = mapped_column(Float, nullable=False)
    sell_price_retail: Mapped[float] = mapped_column(Float, nullable=False)
    sell_price_wholesale: Mapped[float] = mapped_column(Float, nullable=False)
    quantity: Mapped[float] = mapped_column(Float, default=0)
    unit: Mapped[str] = mapped_column(String(20), default="dona")
    warn_count: Mapped[float] = mapped_column(Float, default=0)

    # relationships
    barcodes: Mapped[list["Barcode"]] = relationship(
        back_populates="product",
        cascade="all, delete-orphan"
    )

    sale_items: Mapped[list["SaleItem"]] = relationship(
        back_populates="product"
    )

    def is_low_stock(self) -> bool:
        return self.quantity <= self.warn_count

    def __repr__(self) -> str:
        return f"<Product {self.name}>"
