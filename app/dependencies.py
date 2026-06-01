from fastapi import Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.repositories.customer_repository import CustomerRepository
from app.repositories.order_repository import OrderRepository
from app.repositories.product_repository import ProductRepository
from app.services.customer_service import CustomerService
from app.services.order_service import DashboardService, OrderService
from app.services.product_service import ProductService


def get_product_service(db: Session = Depends(get_db)) -> ProductService:
    return ProductService(ProductRepository(db))


def get_customer_service(db: Session = Depends(get_db)) -> CustomerService:
    return CustomerService(CustomerRepository(db))


def get_order_service(db: Session = Depends(get_db)) -> OrderService:
    db_session = db
    return OrderService(
        OrderRepository(db_session),
        CustomerRepository(db_session),
        ProductRepository(db_session),
    )


def get_dashboard_service(db: Session = Depends(get_db)) -> DashboardService:
    db_session = db
    return DashboardService(
        ProductRepository(db_session),
        CustomerRepository(db_session),
        OrderRepository(db_session),
    )
