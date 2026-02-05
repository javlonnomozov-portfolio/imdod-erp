from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import String, ForeignKey, select
from db import Base

class Barcode(Base):
    __tablename__ = "barcodes"

    id: Mapped[int] = mapped_column(primary_key=True)
    code: Mapped[str] = mapped_column(String(128), unique=True, nullable=False)

    product_id: Mapped[int] = mapped_column(
        ForeignKey("products.id"),
        nullable=False
    )

    product: Mapped["Product"] = relationship(
        back_populates="barcodes"
    )

    @staticmethod
    def get_product_by_code(session, code: str):
        stmt = select(Barcode).where(Barcode.code == code)
        barcode = session.execute(stmt).scalar_one_or_none()
        return barcode.product if barcode else None

    def __repr__(self) -> str:
        return f"<Barcode {self.code}>"
