from sqlalchemy.orm import Session
from db.models.barcode import Barcode
from typing import Optional

class BarcodeService:
    @staticmethod
    def create_barcode(db: Session, product_id: int, code: str) -> Barcode:
        barcode = Barcode(product_id=product_id, code=code)
        db.add(barcode)
        db.commit()
        db.refresh(barcode)
        return barcode
    
    @staticmethod
    def get_product_by_barcode(db: Session, barcode: str) -> Optional[Barcode]:
        return db.query(Barcode).filter(Barcode.code == barcode).first()