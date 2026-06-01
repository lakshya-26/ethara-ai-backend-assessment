from sqlalchemy.exc import IntegrityError

from app.exceptions import BadRequestError, ConflictError, NotFoundError
from app.models import Product
from app.repositories.product_repository import ProductRepository
from app.schemas import ProductCreate, ProductUpdate


class ProductService:
    def __init__(self, repository: ProductRepository):
        self.repository = repository

    def create_product(self, payload: ProductCreate) -> Product:
        product = Product(**payload.model_dump())
        try:
            return self.repository.create(product)
        except IntegrityError:
            self.repository.rollback()
            raise ConflictError(f"Product with SKU '{payload.sku}' already exists")

    def list_products(self) -> list[Product]:
        return self.repository.list_all()

    def get_product(self, product_id: int) -> Product:
        product = self.repository.get_by_id(product_id)
        if not product:
            raise NotFoundError("Product not found")
        return product

    def update_product(self, product_id: int, payload: ProductUpdate) -> Product:
        product = self.get_product(product_id)

        update_data = payload.model_dump(exclude_unset=True)
        if not update_data:
            raise BadRequestError("No fields to update")

        for field, value in update_data.items():
            setattr(product, field, value)

        try:
            return self.repository.save(product)
        except IntegrityError:
            self.repository.rollback()
            raise ConflictError("Product SKU must be unique")

    def delete_product(self, product_id: int) -> None:
        product = self.get_product(product_id)
        self.repository.delete(product)
