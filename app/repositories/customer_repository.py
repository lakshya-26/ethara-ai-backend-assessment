from sqlalchemy.orm import Session

from app.models import Customer, Order


class CustomerRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, customer: Customer) -> Customer:
        self.db.add(customer)
        self.db.commit()
        self.db.refresh(customer)
        return customer

    def get_by_id(self, customer_id: int) -> Customer | None:
        return self.db.query(Customer).filter(Customer.id == customer_id).first()

    def list_all(self) -> list[Customer]:
        return self.db.query(Customer).order_by(Customer.id).all()

    def count(self) -> int:
        return self.db.query(Customer).count()

    def has_orders(self, customer_id: int) -> bool:
        return (
            self.db.query(Order).filter(Order.customer_id == customer_id).first() is not None
        )

    def delete(self, customer: Customer) -> None:
        self.db.delete(customer)
        self.db.commit()

    def rollback(self) -> None:
        self.db.rollback()
