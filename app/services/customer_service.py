from sqlalchemy.exc import IntegrityError

from app.exceptions import ConflictError, NotFoundError
from app.models import Customer
from app.repositories.customer_repository import CustomerRepository
from app.schemas import CustomerCreate


class CustomerService:
    def __init__(self, repository: CustomerRepository):
        self.repository = repository

    def create_customer(self, payload: CustomerCreate) -> Customer:
        customer = Customer(**payload.model_dump())
        try:
            return self.repository.create(customer)
        except IntegrityError:
            self.repository.rollback()
            raise ConflictError(f"Customer with email '{payload.email}' already exists")

    def list_customers(self) -> list[Customer]:
        return self.repository.list_all()

    def get_customer(self, customer_id: int) -> Customer:
        customer = self.repository.get_by_id(customer_id)
        if not customer:
            raise NotFoundError("Customer not found")
        return customer

    def delete_customer(self, customer_id: int) -> None:
        customer = self.get_customer(customer_id)

        if self.repository.has_orders(customer_id):
            raise ConflictError("Cannot delete customer with existing orders")

        self.repository.delete(customer)
