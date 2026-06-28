from contextlib import contextmanager
from datetime import datetime
from sqlalchemy import func, or_

from database.connection import SessionLocal
from app.sales.sale_model import Sale
from app.products.product_model import Product
from app.customers.customer_model import Customer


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


class SaleService:

    # ── Invoice Number ────────────────────────────────────────────────────────

    def generate_invoice_no(self) -> str:
        with _session() as db:
            last = (
                db.query(Sale)
                .order_by(Sale.sale_id.desc())
                .first()
            )
            if not last:
                return "INV-0001"
            try:
                num = int(last.invoice_no.split("-")[1])
            except (IndexError, ValueError):
                num = last.sale_id
            return f"INV-{num + 1:04d}"

    # ── Dropdowns ─────────────────────────────────────────────────────────────

    def get_all_customers(self) -> list:
        with _session() as db:
            customers = (
                db.query(Customer)
                .order_by(Customer.name.asc())
                .all()
            )
            db.expunge_all()
            return customers

    def get_all_products(self) -> list:
        with _session() as db:
            products = (
                db.query(Product)
                .order_by(Product.product_name.asc())
                .all()
            )
            db.expunge_all()
            return products

    def get_product(self, product_name: str):
        with _session() as db:
            product = (
                db.query(Product)
                .filter(Product.product_name == product_name)
                .first()
            )
            if product:
                db.expunge(product)
            return product

    def get_product_by_id(self, product_id: int):
        with _session() as db:
            product = db.get(Product, product_id)
            if product:
                db.expunge(product)
            return product

    # ── CREATE ────────────────────────────────────────────────────────────────

    def add_sale(
        self,
        customer_name: str,
        product_name: str,
        quantity: int,
        payment_mode: str = "Cash",
        notes: str = "",
    ) -> str:
        if not customer_name or not customer_name.strip():
            raise ValueError("Customer name is required.")
        if not product_name or not product_name.strip():
            raise ValueError("Product name is required.")
        if quantity <= 0:
            raise ValueError("Quantity must be greater than 0.")

        with _session() as db:
            product = (
                db.query(Product)
                .filter(Product.product_name == product_name)
                .first()
            )
            if not product:
                raise ValueError(f"Product '{product_name}' not found.")
            if quantity > int(product.stock_quantity or 0):
                raise ValueError(
                    f"Insufficient stock. Available: {product.stock_quantity}"
                )

            invoice_no   = self.generate_invoice_no()
            rate         = float(product.selling_price or 0)
            gst_percent  = float(product.gst_percent or 0)
            subtotal     = round(quantity * rate, 2)
            gst_amount   = round(subtotal * gst_percent / 100, 2)
            total_amount = round(subtotal + gst_amount, 2)

            sale = Sale(
                invoice_no    = invoice_no,
                sale_date     = datetime.now(),
                customer_name = customer_name.strip(),
                product_name  = product_name.strip(),
                hsn_code      = product.hsn_code,
                unit          = getattr(product, "unit", "PCS") or "PCS",
                gst_percent   = gst_percent,
                quantity      = quantity,
                rate          = rate,
                subtotal      = subtotal,
                gst_amount    = gst_amount,
                total_amount  = total_amount,
                payment_mode  = payment_mode,
                notes         = notes.strip(),
            )
            db.add(sale)
            product.stock_quantity = int(product.stock_quantity or 0) - quantity

            db.flush()
            invoice_no_saved = sale.invoice_no

            try:
                from app.loyalty.loyalty_service import LoyaltyService
                points = int(total_amount // 1000)
                if points > 0:
                    LoyaltyService().add_points(customer_name, points)
            except Exception:
                pass

            return invoice_no_saved

    # ── DELETE ────────────────────────────────────────────────────────────────

    def delete_sale(self, sale_id: int, restore_stock: bool = True) -> None:
        """
        Delete a sale by sale_id.
        If restore_stock=True, adds the sold quantity back to product stock.
        """
        with _session() as db:
            sale = db.get(Sale, sale_id)
            if not sale:
                raise LookupError(f"Sale ID {sale_id} not found.")

            if restore_stock:
                product = (
                    db.query(Product)
                    .filter(Product.product_name == sale.product_name)
                    .first()
                )
                if product:
                    product.stock_quantity = (
                        int(product.stock_quantity or 0) + int(sale.quantity or 0)
                    )

            db.delete(sale)

    # ── READ ──────────────────────────────────────────────────────────────────

    def get_all_sales(self) -> list:
        with _session() as db:
            sales = (
                db.query(Sale)
                .order_by(Sale.sale_id.desc())
                .all()
            )
            db.expunge_all()
            return sales

    def get_sale_by_id(self, sale_id: int):
        with _session() as db:
            sale = db.get(Sale, sale_id)
            if sale:
                db.expunge(sale)
            return sale

    def get_sale_by_invoice(self, invoice_no: str):
        with _session() as db:
            sale = (
                db.query(Sale)
                .filter(Sale.invoice_no == invoice_no)
                .first()
            )
            if sale:
                db.expunge(sale)
            return sale

    def search_sales(self, keyword: str) -> list:
        with _session() as db:
            kw = f"%{keyword.strip()}%"
            sales = (
                db.query(Sale)
                .filter(
                    or_(
                        Sale.customer_name.ilike(kw),
                        Sale.product_name.ilike(kw),
                        Sale.invoice_no.ilike(kw),
                        Sale.payment_mode.ilike(kw),
                    )
                )
                .order_by(Sale.sale_id.desc())
                .all()
            )
            db.expunge_all()
            return sales

    def get_today_sales(self) -> list:
        with _session() as db:
            today = datetime.now().date()
            sales = (
                db.query(Sale)
                .filter(func.date(Sale.sale_date) == today)
                .order_by(Sale.sale_id.desc())
                .all()
            )
            db.expunge_all()
            return sales

    def get_sales_by_customer(self, customer_name: str) -> list:
        with _session() as db:
            sales = (
                db.query(Sale)
                .filter(Sale.customer_name.ilike(f"%{customer_name}%"))
                .order_by(Sale.sale_id.desc())
                .all()
            )
            db.expunge_all()
            return sales

    # ── STATS ─────────────────────────────────────────────────────────────────

    def get_total_revenue(self) -> float:
        with _session() as db:
            return float(
                db.query(func.coalesce(func.sum(Sale.total_amount), 0)).scalar()
            )

    def get_today_revenue(self) -> float:
        with _session() as db:
            today = datetime.now().date()
            return float(
                db.query(func.coalesce(func.sum(Sale.total_amount), 0))
                .filter(func.date(Sale.sale_date) == today)
                .scalar()
            )

    def get_total_count(self) -> int:
        with _session() as db:
            return db.query(func.count(Sale.sale_id)).scalar() or 0

    def get_fast_moving_items(self, limit: int = 50) -> list:
        with _session() as db:
            return (
                db.query(
                    Sale.product_name,
                    func.sum(Sale.quantity).label("qty"),
                    func.sum(Sale.total_amount).label("sales"),
                )
                .group_by(Sale.product_name)
                .order_by(func.sum(Sale.quantity).desc())
                .limit(limit)
                .all()
            )