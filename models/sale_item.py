from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import ForeignKey, Float
from db import Base


class SaleItem(Base):
    __tablename__ = "sale_items"

    id: Mapped[int] = mapped_column(primary_key=True)

    sale_id: Mapped[int] = mapped_column(
        ForeignKey("sales.id"),
        nullable=False
    )

    product_id: Mapped[int] = mapped_column(
        ForeignKey("products.id"),
        nullable=False
    )

    quantity: Mapped[float] = mapped_column(Float, nullable=False)
    price: Mapped[float] = mapped_column(Float, nullable=False)

    sale: Mapped["Sale"] = relationship(
        back_populates="items"
    )

    product: Mapped["Product"] = relationship(
        back_populates="sale_items"
    )

    def get_total(self) -> float:
        return self.quantity * self.price

    def __repr__(self) -> str:
        return f"<SaleItem product={self.product_id} qty={self.quantity}>"
