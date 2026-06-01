from sqlalchemy.orm import Session

from app.models import Product


class ProductRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, product: Product) -> Product:
        self.db.add(product)
        self.db.commit()
        self.db.refresh(product)
        return product

    def get_by_id(self, product_id: int) -> Product | None:
        return self.db.query(Product).filter(Product.id == product_id).first()

    def list_all(self) -> list[Product]:
        return self.db.query(Product).order_by(Product.id).all()

    def list_low_stock(self, threshold: int) -> list[Product]:
        return (
            self.db.query(Product)
            .filter(Product.quantity_in_stock <= threshold)
            .order_by(Product.quantity_in_stock.asc())
            .all()
        )

    def count(self) -> int:
        return self.db.query(Product).count()

    def save(self, product: Product) -> Product:
        self.db.commit()
        self.db.refresh(product)
        return product

    def delete(self, product: Product) -> None:
        self.db.delete(product)
        self.db.commit()

    def rollback(self) -> None:
        self.db.rollback()
