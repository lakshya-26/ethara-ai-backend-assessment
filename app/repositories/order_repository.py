from sqlalchemy.orm import Session, joinedload

from app.models import Order, OrderItem, Product


class OrderRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, order: Order) -> Order:
        self.db.add(order)
        self.db.commit()
        self.db.refresh(order)
        return self.get_by_id_with_details(order.id)

    def get_by_id(self, order_id: int) -> Order | None:
        return self.db.query(Order).filter(Order.id == order_id).first()

    def get_by_id_with_details(self, order_id: int) -> Order | None:
        return (
            self.db.query(Order)
            .options(
                joinedload(Order.customer),
                joinedload(Order.items).joinedload(OrderItem.product),
            )
            .filter(Order.id == order_id)
            .first()
        )

    def list_all_with_details(self) -> list[Order]:
        return (
            self.db.query(Order)
            .options(
                joinedload(Order.customer),
                joinedload(Order.items).joinedload(OrderItem.product),
            )
            .order_by(Order.id.desc())
            .all()
        )

    def get_with_items(self, order_id: int) -> Order | None:
        return (
            self.db.query(Order)
            .options(joinedload(Order.items))
            .filter(Order.id == order_id)
            .first()
        )

    def count(self) -> int:
        return self.db.query(Order).count()

    def delete(self, order: Order) -> None:
        self.db.delete(order)
        self.db.commit()

    def get_product(self, product_id: int) -> Product | None:
        return self.db.query(Product).filter(Product.id == product_id).first()

    def get_products_by_ids(self, product_ids: list[int]) -> list[Product]:
        return self.db.query(Product).filter(Product.id.in_(product_ids)).all()
