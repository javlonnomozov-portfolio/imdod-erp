from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import ForeignKey, DateTime, Float
from datetime import datetime
from db import Base


class Sale(Base):
    __tablename__ = "sales"

    id: Mapped[int] = mapped_column(primary_key=True)
    seller_id: Mapped[int] = mapped_column(
        ForeignKey("users.id"),
        nullable=False
    )

    datetime: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow
    )

    total_sum: Mapped[float] = mapped_column(Float, default=0)

    items: Mapped[list["SaleItem"]] = relationship(
        back_populates="sale",
        cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return f"<Sale #{self.id} total={self.total_sum}>"
