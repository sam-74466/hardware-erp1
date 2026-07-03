from contextlib import contextmanager
from datetime import datetime
from sqlalchemy import func, or_

from database.connection import SessionLocal
from app.sales.sale_model import Sale, SaleItem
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
            last = db.query(Sale).order_by(Sale.sale_id.desc()).first()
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
            rows = db.query(Customer).order_by(Customer.name.asc()).all()
            db.expunge_all()
            return rows

    def get_all_products(self) -> list:
        with _session() as db:
            rows = db.query(Product).order_by(Product.product_name.asc()).all()
            db.expunge_all()
            return rows

    def get_product(self, product_name: str):
        with _session() as db:
            p = db.query(Product).filter(Product.product_name == product_name).first()
            if p:
                db.expunge(p)
            return p

    def get_product_by_id(self, product_id: int):
        with _session() as db:
            p = db.get(Product, product_id)
            if p:
                db.expunge(p)
            return p

    # ── CREATE ────────────────────────────────────────────────────────────────

    def add_sale(
        self,
        customer_name: str,
        cart_items: list,           # [{"product_name": str, "quantity": int}, ...]
        payment_mode: str = "Cash",
        customer_mobile: str = "",
        notes: str = "",
        gst_applied: bool = True,   # ← NEW: toggle GST on/off for whole invoice
    ) -> str:
        if not customer_name or not customer_name.strip():
            raise ValueError("Customer name is required.")
        if not cart_items:
            raise ValueError("Add at least one product to the cart.")

        with _session() as db:
            invoice_no = self.generate_invoice_no()

            sale = Sale(
                invoice_no      = invoice_no,
                sale_date       = datetime.now(),
                customer_name   = customer_name.strip(),
                customer_mobile = customer_mobile.strip(),
                payment_mode    = payment_mode,
                notes           = notes.strip(),
                gst_applied     = gst_applied,
                subtotal        = 0,
                gst_amount      = 0,
                total_amount    = 0,
            )
            db.add(sale)
            db.flush()

            grand_subtotal = 0.0
            grand_gst      = 0.0
            grand_total    = 0.0

            for line in cart_items:
                product_name = line["product_name"]
                quantity     = int(line["quantity"])

                if quantity <= 0:
                    raise ValueError(f"Invalid quantity for '{product_name}'.")

                product = (
                    db.query(Product)
                    .filter(Product.product_name == product_name)
                    .first()
                )
                if not product:
                    raise ValueError(f"Product '{product_name}' not found.")
                if quantity > int(product.stock_quantity or 0):
                    raise ValueError(
                        f"'{product_name}': only {product.stock_quantity} in stock."
                    )

                rate        = float(product.selling_price or 0)
                gst_percent = float(product.gst_percent or 0)
                subtotal    = round(quantity * rate, 2)

                # Apply GST only if flag is True
                gst_amount   = round(subtotal * gst_percent / 100, 2) if gst_applied else 0.0
                total_amount = round(subtotal + gst_amount, 2)

                item = SaleItem(
                    sale_id      = sale.sale_id,
                    product_id   = product.product_id,
                    product_name = product.product_name,
                    hsn_code     = product.hsn_code,
                    unit         = getattr(product, "unit", "PCS") or "PCS",
                    gst_percent  = gst_percent if gst_applied else 0,
                    quantity     = quantity,
                    rate         = rate,
                    subtotal     = subtotal,
                    gst_amount   = gst_amount,
                    total_amount = total_amount,
                )
                db.add(item)

                product.stock_quantity = int(product.stock_quantity or 0) - quantity

                grand_subtotal += subtotal
                grand_gst      += gst_amount
                grand_total    += total_amount

            sale.subtotal     = round(grand_subtotal, 2)
            sale.gst_amount   = round(grand_gst, 2)
            sale.total_amount = round(grand_total, 2)

            db.flush()
            saved_invoice = sale.invoice_no

            try:
                from app.loyalty.loyalty_service import LoyaltyService
                points = int(sale.total_amount // 1000)
                if points > 0:
                    LoyaltyService().add_points(customer_name, points)
            except Exception:
                pass

            return saved_invoice

    # ── DELETE ────────────────────────────────────────────────────────────────

    def delete_sale(self, invoice_no: str) -> bool:
        """Delete invoice + items; restore stock for each line."""
        with _session() as db:
            sale = (
                db.query(Sale)
                .filter(Sale.invoice_no == invoice_no)
                .first()
            )
            if not sale:
                return False

            for item in sale.items:
                if item.product_id:
                    product = db.get(Product, item.product_id)
                    if product:
                        product.stock_quantity = (
                            int(product.stock_quantity or 0) + int(item.quantity or 0)
                        )

            db.delete(sale)   # cascades to sale_items
            return True

    # ── READ ──────────────────────────────────────────────────────────────────

    def get_all_sales(self) -> list:
        with _session() as db:
            sales = db.query(Sale).order_by(Sale.sale_id.desc()).all()
            for s in sales:
                _ = s.items
            db.expunge_all()
            return sales

    def get_sale_by_invoice(self, invoice_no: str):
        with _session() as db:
            sale = (
                db.query(Sale)
                .filter(Sale.invoice_no == invoice_no)
                .first()
            )
            if sale:
                _ = sale.items
                db.expunge_all()
            return sale

    def search_sales(self, keyword: str) -> list:
        with _session() as db:
            kw = f"%{keyword.strip()}%"
            sub = (
                db.query(SaleItem.sale_id)
                .filter(SaleItem.product_name.ilike(kw))
                .subquery()
            )
            sales = (
                db.query(Sale)
                .filter(
                    or_(
                        Sale.customer_name.ilike(kw),
                        Sale.invoice_no.ilike(kw),
                        Sale.sale_id.in_(sub),
                    )
                )
                .order_by(Sale.sale_id.desc())
                .all()
            )
            for s in sales:
                _ = s.items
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
            for s in sales:
                _ = s.items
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
            for s in sales:
                _ = s.items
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
                    SaleItem.product_name,
                    func.sum(SaleItem.quantity).label("qty"),
                    func.sum(SaleItem.total_amount).label("sales"),
                )
                .group_by(SaleItem.product_name)
                .order_by(func.sum(SaleItem.quantity).desc())
                .limit(limit)
                .all()
            )