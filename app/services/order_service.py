from decimal import Decimal

from app.config import settings
from app.exceptions import BadRequestError, NotFoundError
from app.models import Order, OrderItem
from app.repositories.customer_repository import CustomerRepository
from app.repositories.order_repository import OrderRepository
from app.repositories.product_repository import ProductRepository
from app.schemas import DashboardSummary, OrderCreate, OrderItemResponse, OrderResponse, ProductResponse


class OrderService:
    def __init__(
        self,
        order_repository: OrderRepository,
        customer_repository: CustomerRepository,
        product_repository: ProductRepository,
    ):
        self.order_repository = order_repository
        self.customer_repository = customer_repository
        self.product_repository = product_repository

    @staticmethod
    def serialize_order(order: Order) -> OrderResponse:
        items = [
            OrderItemResponse(
                id=item.id,
                product_id=item.product_id,
                quantity=item.quantity,
                unit_price=item.unit_price,
                line_total=item.line_total,
                product_name=item.product.name if item.product else None,
                product_sku=item.product.sku if item.product else None,
            )
            for item in order.items
        ]
        return OrderResponse(
            id=order.id,
            customer_id=order.customer_id,
            total_amount=order.total_amount,
            created_at=order.created_at,
            customer_name=order.customer.full_name if order.customer else None,
            customer_email=order.customer.email if order.customer else None,
            items=items,
        )

    def create_order(self, payload: OrderCreate) -> OrderResponse:
        customer = self.customer_repository.get_by_id(payload.customer_id)
        if not customer:
            raise NotFoundError("Customer not found")

        product_ids = [item.product_id for item in payload.items]
        products = self.order_repository.get_products_by_ids(product_ids)
        products_by_id = {product.id: product for product in products}

        if len(products_by_id) != len(product_ids):
            missing = set(product_ids) - set(products_by_id.keys())
            raise NotFoundError(f"Products not found: {sorted(missing)}")

        for item in payload.items:
            product = products_by_id[item.product_id]
            if product.quantity_in_stock < item.quantity:
                raise BadRequestError(
                    f"Insufficient stock for product '{product.name}' (SKU: {product.sku}). "
                    f"Available: {product.quantity_in_stock}, requested: {item.quantity}"
                )

        total_amount = Decimal("0")
        order_items: list[OrderItem] = []

        for item in payload.items:
            product = products_by_id[item.product_id]
            unit_price = Decimal(str(product.price))
            line_total = unit_price * item.quantity
            total_amount += line_total

            order_items.append(
                OrderItem(
                    product_id=product.id,
                    quantity=item.quantity,
                    unit_price=unit_price,
                    line_total=line_total,
                )
            )
            product.quantity_in_stock -= item.quantity

        order = Order(customer_id=customer.id, total_amount=total_amount, items=order_items)
        created_order = self.order_repository.create(order)
        return self.serialize_order(created_order)

    def list_orders(self) -> list[OrderResponse]:
        orders = self.order_repository.list_all_with_details()
        return [self.serialize_order(order) for order in orders]

    def get_order(self, order_id: int) -> OrderResponse:
        order = self.order_repository.get_by_id_with_details(order_id)
        if not order:
            raise NotFoundError("Order not found")
        return self.serialize_order(order)

    def delete_order(self, order_id: int) -> None:
        order = self.order_repository.get_with_items(order_id)
        if not order:
            raise NotFoundError("Order not found")

        for item in order.items:
            product = self.order_repository.get_product(item.product_id)
            if product:
                product.quantity_in_stock += item.quantity

        self.order_repository.delete(order)


class DashboardService:
    def __init__(
        self,
        product_repository: ProductRepository,
        customer_repository: CustomerRepository,
        order_repository: OrderRepository,
    ):
        self.product_repository = product_repository
        self.customer_repository = customer_repository
        self.order_repository = order_repository

    def get_summary(self) -> DashboardSummary:
        low_stock_products = self.product_repository.list_low_stock(settings.low_stock_threshold)

        return DashboardSummary(
            total_products=self.product_repository.count(),
            total_customers=self.customer_repository.count(),
            total_orders=self.order_repository.count(),
            low_stock_products=[ProductResponse.model_validate(p) for p in low_stock_products],
        )
