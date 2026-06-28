from contextlib import contextmanager
from datetime import datetime

from database.connection import SessionLocal
from app.products.product_model import Product


@contextmanager
def _session():
    db = SessionLocal()
    try:
        yield db
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


class InventoryService:

    # ─────────────────────────────────────────────────────
    # READ
    # ─────────────────────────────────────────────────────
    def get_all_products(self) -> list[Product]:
        with _session() as db:
            products = (
                db.query(Product)
                .order_by(Product.product_name)
                .all()
            )
            db.expunge_all()
            return products

    def get_product_by_id(self, product_id: int):
        with _session() as db:
            p = db.get(Product, product_id)
            if p:
                db.expunge(p)
            return p

    def search_products(self, keyword: str) -> list[Product]:
        with _session() as db:
            kw = f"%{keyword.strip()}%"
            products = (
                db.query(Product)
                .filter(
                    Product.product_name.ilike(kw)
                    | Product.category.ilike(kw)
                )
                .order_by(Product.product_name)
                .all()
            )
            db.expunge_all()
            return products

    def get_low_stock_products(self) -> list[Product]:
        with _session() as db:
            products = db.query(Product).all()
            low = [p for p in products if p.stock_quantity <= p.min_stock_alert]
            db.expunge_all()
            return low

    def get_out_of_stock_products(self) -> list[Product]:
        with _session() as db:
            products = db.query(Product).filter(Product.stock_quantity == 0).all()
            db.expunge_all()
            return products

    def get_products_by_category(self, category: str) -> list[Product]:
        with _session() as db:
            products = (
                db.query(Product)
                .filter(Product.category == category)
                .order_by(Product.product_name)
                .all()
            )
            db.expunge_all()
            return products

    def get_all_categories(self) -> list[str]:
        products = self.get_all_products()
        seen = []
        for p in products:
            if p.category and p.category not in seen:
                seen.append(p.category)
        return sorted(seen)

    # ─────────────────────────────────────────────────────
    # STOCK OPERATIONS
    # ─────────────────────────────────────────────────────
    def stock_in(self, product_id: int, qty: int):
        if qty <= 0:
            raise ValueError("Quantity must be greater than zero.")
        with _session() as db:
            product = db.get(Product, product_id)
            if not product:
                raise LookupError("Product not found.")
            product.stock_quantity += qty

    def stock_out(self, product_id: int, qty: int):
        if qty <= 0:
            raise ValueError("Quantity must be greater than zero.")
        with _session() as db:
            product = db.get(Product, product_id)
            if not product:
                raise LookupError("Product not found.")
            if qty > product.stock_quantity:
                raise ValueError(
                    f"Only {product.stock_quantity} units available."
                )
            product.stock_quantity -= qty

    # ─────────────────────────────────────────────────────
    # SUMMARY
    # ─────────────────────────────────────────────────────
    def get_total_products(self) -> int:
        with _session() as db:
            return db.query(Product).count()

    def get_total_stock_units(self) -> int:
        products = self.get_all_products()
        return sum(p.stock_quantity for p in products)

    def get_inventory_value(self) -> float:
        products = self.get_all_products()
        return round(
            sum(float(p.purchase_price) * p.stock_quantity for p in products), 2
        )

    def get_low_stock_count(self) -> int:
        return len(self.get_low_stock_products())

    def get_inventory_as_dicts(self) -> list[dict]:
        products = self.get_all_products()
        return [
            {
                "ID":              p.product_id,
                "Product":         p.product_name,
                "Category":        p.category or "",
                "Stock":           p.stock_quantity,
                "Min Stock":       p.min_stock_alert,
                "Purchase Price":  float(p.purchase_price or 0),
                "Inventory Value": round(float(p.purchase_price or 0) * p.stock_quantity, 2),
                "Status":          "LOW STOCK" if p.stock_quantity <= p.min_stock_alert else "OK",
            }
            for p in products
        ]
    def add_product(self, data):

         with _session() as db:

            product = Product(**data)
       
            db.add(product)
    def product_exists(self, product_name):

        with _session() as db:
    
            return (
                db.query(Product)
                .filter(
                    Product.product_name == product_name
                )
                .first()
                is not None
            )