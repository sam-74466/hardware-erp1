from sqlalchemy import or_
from database.connection import SessionLocal
from app.products.product_model import Product


class ProductService:

    # ── Create ────────────────────────────────────────────────────────────────
    def add_product(
        self,
        product_name: str,
        category: str = "",
        brand: str = "",
        unit: str = "PCS",
        hsn_code: str = "",
        gst_percent: float = 0.0,
        purchase_price: float = 0.0,
        selling_price: float = 0.0,
        stock_quantity: int = 0,
        min_stock_alert: int = 10,
        description: str = "",
        barcode: str = "",
    ) -> int:
        with SessionLocal() as session:
            product = Product(
                product_name=product_name.strip(),
                category=category.strip(),
                brand=brand.strip(),
                unit=unit,
                hsn_code=hsn_code.strip(),
                gst_percent=gst_percent,
                purchase_price=purchase_price,
                selling_price=selling_price,
                stock_quantity=stock_quantity,
                min_stock_alert=min_stock_alert,
                description=description.strip(),
                barcode=barcode.strip() or None,
            )

            session.add(product)
            session.commit()
            session.refresh(product)

            return product.product_id

    # ── Read ──────────────────────────────────────────────────────────────────
    def get_all_products(self) -> list:
        with SessionLocal() as session:
            products = (
                session.query(Product)
                .order_by(Product.product_name.asc())
                .all()
            )

            session.expunge_all()
            return products

    def get_product_by_id(self, product_id: int):
        with SessionLocal() as session:
            product = session.get(Product, product_id)

            if product:
                session.expunge(product)

            return product

    def search_products(self, keyword: str) -> list:
        kw = f"%{keyword}%"

        with SessionLocal() as session:
            products = (
                session.query(Product)
                .filter(
                    or_(
                        Product.product_name.ilike(kw),
                        Product.brand.ilike(kw),
                        Product.category.ilike(kw),
                        Product.barcode.ilike(kw),
                        Product.hsn_code.ilike(kw),
                    )
                )
                .order_by(Product.product_name.asc())
                .all()
            )

            session.expunge_all()
            return products

    def get_low_stock_products(self) -> list:
        with SessionLocal() as session:
            products = (
                session.query(Product)
                .filter(
                    Product.stock_quantity <= Product.min_stock_alert
                )
                .order_by(Product.stock_quantity.asc())
                .all()
            )

            session.expunge_all()
            return products

    # ── Update ────────────────────────────────────────────────────────────────
    def update_product(
        self,
        product_id: int,
        product_name: str,
        category: str = "",
        brand: str = "",
        unit: str = "PCS",
        hsn_code: str = "",
        gst_percent: float = 0.0,
        purchase_price: float = 0.0,
        selling_price: float = 0.0,
        stock_quantity: int = 0,
        min_stock_alert: int = 10,
        description: str = "",
        barcode: str = "",
    ) -> bool:

        with SessionLocal() as session:
            product = session.get(Product, product_id)

            if not product:
                return False

            product.product_name = product_name.strip()
            product.category = category.strip()
            product.brand = brand.strip()
            product.unit = unit
            product.hsn_code = hsn_code.strip()
            product.gst_percent = gst_percent
            product.purchase_price = purchase_price
            product.selling_price = selling_price
            product.stock_quantity = stock_quantity
            product.min_stock_alert = min_stock_alert
            product.description = description.strip()
            product.barcode = barcode.strip() or None

            session.commit()

            return True

    def update_stock(self, product_id: int, quantity_change: int) -> bool:
        with SessionLocal() as session:
            product = session.get(Product, product_id)

            if not product:
                return False

            product.stock_quantity = max(
                0,
                int(product.stock_quantity or 0) + quantity_change
            )

            session.commit()

            return True

    # ── Delete ────────────────────────────────────────────────────────────────
    def delete_product(self, product_id: int) -> bool:
        with SessionLocal() as session:
            product = session.get(Product, product_id)

            if not product:
                return False

            session.delete(product)
            session.commit()

            return True

    # ── Statistics ────────────────────────────────────────────────────────────
    def get_total_count(self) -> int:
        with SessionLocal() as session:
            return session.query(Product).count()

    def get_low_stock_count(self) -> int:
        with SessionLocal() as session:
            return (
                session.query(Product)
                .filter(
                    Product.stock_quantity <= Product.min_stock_alert
                )
                .count()
            )