from typing import Optional, List
from sqlalchemy import select
from sqlalchemy.orm import Session

from models import Product, Barcode


class ProductService:
    """
    Product bilan bog‘liq barcha biznes-logika shu yerda bo‘ladi.
    Telegram yoki Flask bu yerdan foydalanadi.
    """

    @staticmethod
    def get_by_id(session: Session, product_id: int) -> Optional[Product]:
        return session.get(Product, product_id)

    # ===============================
    # SEARCH (asosiy metod)
    # ===============================
    @staticmethod
    def search(session: Session, query: str) -> List[Product]:
        """
        Qidiruv:
        1) Agar query barcode bo‘lsa → Barcode orqali Product
        2) Aks holda → Product name LIKE %query%
        """

        query = query.strip()

        if not query:
            return []

        # 1️⃣ Barcode orqali qidirish
        barcode_stmt = select(Barcode).where(Barcode.code == query)
        barcode = session.execute(barcode_stmt).scalar_one_or_none()

        if barcode:
            return [barcode.product]

        # 2️⃣ Nomi bo‘yicha qidirish
        product_stmt = (
            select(Product)
            .where(Product.name.ilike(f"%{query}%"))
            .order_by(Product.name)
            .limit(20)
        )

        return list(session.execute(product_stmt).scalars().all())

    # ===============================
    # LOW STOCK
    # ===============================
    @staticmethod
    def get_low_stock(session: Session) -> List[Product]:
        stmt = select(Product).where(Product.quantity <= Product.warn_count)
        return list(session.execute(stmt).scalars().all())

    # ===============================
    # STOCK UPDATE
    # ===============================
    @staticmethod
    def decrease_stock(session: Session, product: Product, qty: float) -> None:
        if qty <= 0:
            raise ValueError("Quantity must be positive")

        if product.quantity < qty:
            raise ValueError("Not enough stock")

        product.quantity -= qty
