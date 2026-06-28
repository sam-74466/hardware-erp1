from sqlalchemy import func, and_, or_, extract
from database.connection import SessionLocal
from app.purchases.purchase_model import Purchase, PaymentStatus, PurchaseStatus, PaymentMode
from app.products.product_model import Product
from datetime import date, datetime
from decimal import Decimal
import logging

logger = logging.getLogger(__name__)


class PurchaseServiceError(Exception):
    """Base exception for PurchaseService errors."""
    pass


class ProductNotFoundError(PurchaseServiceError):
    pass


class InsufficientStockError(PurchaseServiceError):
    pass


class PurchaseService:

    # ─── Purchase Number Generation ───────────────────────────────────────────

    def generate_purchase_no(self, session, financial_year: str = None) -> str:
        """Generate a unique purchase number scoped to financial year."""
        if not financial_year:
            today = date.today()
            fy_start = today.year if today.month >= 4 else today.year - 1
            financial_year = f"{fy_start}-{str(fy_start + 1)[-2:]}"  # e.g. "2025-26"

        count = (
            session.query(Purchase)
            .filter(Purchase.financial_year == financial_year)
            .count()
        )
        return f"PUR/{financial_year}/{count + 1:04d}"   # e.g. PUR/2025-26/0001

    # ─── Product Queries ──────────────────────────────────────────────────────

    def get_all_products(self) -> list:
        with SessionLocal() as session:
            return (
                session.query(Product)
                .order_by(Product.product_name)
                .all()
            )

    def get_product(self, product_name: str = None, product_id: int = None) -> Product:
        with SessionLocal() as session:
            query = session.query(Product)
            if product_id:
                return query.filter(Product.product_id == product_id).first()
            if product_name:
                return query.filter(Product.product_name == product_name).first()
            raise PurchaseServiceError("Provide product_name or product_id")

    def get_product_by_code(self, product_code: str) -> Product:
        with SessionLocal() as session:
            return (
                session.query(Product)
                .filter(Product.product_code == product_code)
                .first()
            )

    # ─── Add Purchase ─────────────────────────────────────────────────────────

    def add_purchase(
        self,
        supplier_name:      str,
        supplier_gst:       str,
        product_name:       str,
        quantity:           float,
        rate:               float,
        payment_mode:       PaymentMode,
        # Optional ERP fields
        supplier_id:        int     = None,
        supplier_phone:     str     = None,
        supplier_email:     str     = None,
        supplier_address:   str     = None,
        product_id:         int     = None,
        product_code:       str     = None,
        unit:               str     = None,
        reference_no:       str     = None,
        discount_percent:   float   = 0.0,
        other_charges:      float   = 0.0,
        is_interstate:      bool    = False,
        expected_delivery:  datetime = None,
        due_date:           datetime = None,
        payment_reference:  str     = None,
        bank_name:          str     = None,
        warehouse_location: str     = None,
        notes:              str     = None,
        created_by:         str     = None,
    ) -> Purchase:

        with SessionLocal() as session:
            try:
                # ── Fetch product ──────────────────────────────────────────
                product = (
                    session.query(Product)
                    .filter(Product.product_name == product_name)
                    .first()
                )
                if not product:
                    raise ProductNotFoundError(f"Product '{product_name}' not found")

                # ── Financial year ─────────────────────────────────────────
                today = date.today()
                fy_start = today.year if today.month >= 4 else today.year - 1
                financial_year = f"{fy_start}-{str(fy_start + 1)[-2:]}"

                # ── Price calculation ──────────────────────────────────────
                quantity        = Decimal(str(quantity))
                rate            = Decimal(str(rate))
                gst_percent     = Decimal(str(float(product.gst_percent)))
                discount_pct    = Decimal(str(discount_percent))
                other_charges   = Decimal(str(other_charges))

                gross_amount    = quantity * rate
                discount_amount = (gross_amount * discount_pct / 100).quantize(Decimal("0.01"))
                subtotal        = gross_amount - discount_amount

                # ── GST split: IGST for interstate, CGST+SGST for local ───
                if is_interstate:
                    igst_percent = gst_percent
                    igst_amount  = (subtotal * igst_percent / 100).quantize(Decimal("0.01"))
                    cgst_percent = cgst_amount = Decimal("0")
                    sgst_percent = sgst_amount = Decimal("0")
                    gst_amount   = igst_amount
                else:
                    igst_percent = igst_amount = Decimal("0")
                    cgst_percent = (gst_percent / 2).quantize(Decimal("0.01"))
                    sgst_percent = cgst_percent
                    cgst_amount  = (subtotal * cgst_percent / 100).quantize(Decimal("0.01"))
                    sgst_amount  = cgst_amount
                    gst_amount   = cgst_amount + sgst_amount

                raw_total    = subtotal + gst_amount + other_charges
                round_off    = (round(float(raw_total)) - float(raw_total))
                total_amount = raw_total + Decimal(str(round_off))
                balance_due  = total_amount

                # ── Create purchase record ─────────────────────────────────
                purchase = Purchase(
                    purchase_no         = self.generate_purchase_no(session, financial_year),
                    reference_no        = reference_no,
                    financial_year      = financial_year,

                    supplier_id         = supplier_id,
                    supplier_name       = supplier_name,
                    supplier_gst        = supplier_gst,
                    supplier_phone      = supplier_phone,
                    supplier_email      = supplier_email,
                    supplier_address    = supplier_address,

                    product_id          = product_id or product.product_id,
                    product_name        = product_name,
                    product_code        = product_code or getattr(product, "product_code", None),
                    unit                = unit or getattr(product, "unit", None),
                    quantity_ordered    = quantity,
                    quantity_received   = quantity,      # assume immediate receipt; adjust if GRN flow
                    rate                = rate,

                    gst_percent         = gst_percent,
                    cgst_percent        = cgst_percent,
                    sgst_percent        = sgst_percent,
                    igst_percent        = igst_percent,
                    cgst_amount         = cgst_amount,
                    sgst_amount         = sgst_amount,
                    igst_amount         = igst_amount,
                    gst_amount          = gst_amount,

                    discount_percent    = discount_pct,
                    discount_amount     = discount_amount,
                    subtotal            = subtotal,
                    other_charges       = other_charges,
                    round_off           = Decimal(str(round_off)),
                    total_amount        = total_amount,
                    amount_paid         = Decimal("0"),
                    balance_due         = balance_due,

                    payment_mode        = payment_mode,
                    payment_status      = PaymentStatus.PENDING,
                    payment_reference   = payment_reference,
                    bank_name           = bank_name,
                    due_date            = due_date,

                    status              = PurchaseStatus.CONFIRMED,
                    is_interstate       = is_interstate,
                    expected_delivery   = expected_delivery,
                    warehouse_location  = warehouse_location,
                    notes               = notes,
                    created_by          = created_by,
                )

                session.add(purchase)
                product.stock_quantity = (product.stock_quantity or 0) + float(quantity)
                session.commit()
                session.refresh(purchase)

                logger.info(f"Purchase created: {purchase.purchase_no} | ₹{total_amount}")
                return purchase

            except PurchaseServiceError:
                session.rollback()
                raise
            except Exception as e:
                session.rollback()
                logger.error(f"add_purchase failed: {e}")
                raise PurchaseServiceError(f"Failed to create purchase: {e}") from e

    # ─── Payment Update ───────────────────────────────────────────────────────

    def record_payment(
        self,
        purchase_id:        int,
        amount_paid:        float,
        payment_reference:  str = None,
        payment_date:       datetime = None,
    ) -> Purchase:
        with SessionLocal() as session:
            purchase = session.query(Purchase).filter(Purchase.purchase_id == purchase_id).first()
            if not purchase:
                raise PurchaseServiceError(f"Purchase {purchase_id} not found")

            paid            = Decimal(str(amount_paid))
            purchase.amount_paid  = (purchase.amount_paid or Decimal("0")) + paid
            purchase.balance_due  = purchase.total_amount - purchase.amount_paid
            purchase.payment_date = payment_date or datetime.now()

            if payment_reference:
                purchase.payment_reference = payment_reference

            if purchase.balance_due <= 0:
                purchase.payment_status = PaymentStatus.PAID
                purchase.balance_due    = Decimal("0")
            elif purchase.amount_paid > 0:
                purchase.payment_status = PaymentStatus.PARTIAL

            session.commit()
            session.refresh(purchase)
            return purchase

    # ─── Queries ──────────────────────────────────────────────────────────────

    def get_all_purchases(self, status: PurchaseStatus = None) -> list:
        with SessionLocal() as session:
            query = session.query(Purchase).order_by(Purchase.purchase_id.desc())
            if status:
                query = query.filter(Purchase.status == status)
            return query.all()

    def get_purchase_by_id(self, purchase_id: int) -> Purchase:
        with SessionLocal() as session:
            purchase = session.query(Purchase).filter(Purchase.purchase_id == purchase_id).first()
            if not purchase:
                raise PurchaseServiceError(f"Purchase {purchase_id} not found")
            return purchase

    def get_purchase_by_no(self, purchase_no: str) -> Purchase:
        with SessionLocal() as session:
            return session.query(Purchase).filter(Purchase.purchase_no == purchase_no).first()

    def search_purchases(self, keyword: str) -> list:
        with SessionLocal() as session:
            return (
                session.query(Purchase)
                .filter(or_(
                    Purchase.supplier_name.ilike(f"%{keyword}%"),
                    Purchase.product_name.ilike(f"%{keyword}%"),
                    Purchase.purchase_no.ilike(f"%{keyword}%"),
                    Purchase.reference_no.ilike(f"%{keyword}%"),
                ))
                .order_by(Purchase.purchase_date.desc())
                .all()
            )

    def get_purchases_by_supplier(self, supplier_name: str) -> list:
        with SessionLocal() as session:
            return (
                session.query(Purchase)
                .filter(Purchase.supplier_name.ilike(f"%{supplier_name}%"))
                .order_by(Purchase.purchase_date.desc())
                .all()
            )

    def get_purchases_by_date_range(self, from_date: date, to_date: date) -> list:
        with SessionLocal() as session:
            return (
                session.query(Purchase)
                .filter(and_(
                    func.date(Purchase.purchase_date) >= from_date,
                    func.date(Purchase.purchase_date) <= to_date,
                ))
                .order_by(Purchase.purchase_date.desc())
                .all()
            )

    def get_overdue_purchases(self) -> list:
        with SessionLocal() as session:
            return (
                session.query(Purchase)
                .filter(and_(
                    Purchase.due_date < datetime.now(),
                    Purchase.payment_status != PaymentStatus.PAID,
                    Purchase.is_cancelled == False,
                ))
                .order_by(Purchase.due_date)
                .all()
            )

    def get_purchases_by_financial_year(self, financial_year: str) -> list:
        with SessionLocal() as session:
            return (
                session.query(Purchase)
                .filter(Purchase.financial_year == financial_year)
                .order_by(Purchase.purchase_date)
                .all()
            )

    # ─── Analytics / Dashboard ────────────────────────────────────────────────

    def get_total_purchase_value(self, financial_year: str = None) -> Decimal:
        with SessionLocal() as session:
            query = session.query(func.sum(Purchase.total_amount)).filter(
                Purchase.is_cancelled == False
            )
            if financial_year:
                query = query.filter(Purchase.financial_year == financial_year)
            result = query.scalar()
            return round(result or Decimal("0"), 2)

    def get_today_purchase_value(self) -> Decimal:
        with SessionLocal() as session:
            result = (
                session.query(func.sum(Purchase.total_amount))
                .filter(and_(
                    func.date(Purchase.purchase_date) == date.today(),
                    Purchase.is_cancelled == False,
                ))
                .scalar()
            )
            return round(result or Decimal("0"), 2)

    def get_monthly_purchase_value(self, year: int, month: int) -> Decimal:
        with SessionLocal() as session:
            result = (
                session.query(func.sum(Purchase.total_amount))
                .filter(and_(
                    extract("year",  Purchase.purchase_date) == year,
                    extract("month", Purchase.purchase_date) == month,
                    Purchase.is_cancelled == False,
                ))
                .scalar()
            )
            return round(result or Decimal("0"), 2)

    def get_total_gst_paid(self, financial_year: str = None) -> dict:
        with SessionLocal() as session:
            query = session.query(
                func.sum(Purchase.cgst_amount).label("total_cgst"),
                func.sum(Purchase.sgst_amount).label("total_sgst"),
                func.sum(Purchase.igst_amount).label("total_igst"),
                func.sum(Purchase.gst_amount).label("total_gst"),
            ).filter(Purchase.is_cancelled == False)

            if financial_year:
                query = query.filter(Purchase.financial_year == financial_year)

            row = query.one()
            return {
                "cgst": round(row.total_cgst or 0, 2),
                "sgst": round(row.total_sgst or 0, 2),
                "igst": round(row.total_igst or 0, 2),
                "total_gst": round(row.total_gst or 0, 2),
            }

    def get_supplier_wise_summary(self) -> list[dict]:
        with SessionLocal() as session:
            rows = (
                session.query(
                    Purchase.supplier_name,
                    func.count(Purchase.purchase_id).label("total_orders"),
                    func.sum(Purchase.total_amount).label("total_value"),
                    func.sum(Purchase.balance_due).label("total_outstanding"),
                )
                .filter(Purchase.is_cancelled == False)
                .group_by(Purchase.supplier_name)
                .order_by(func.sum(Purchase.total_amount).desc())
                .all()
            )
            return [
                {
                    "supplier_name":    r.supplier_name,
                    "total_orders":     r.total_orders,
                    "total_value":      round(float(r.total_value or 0), 2),
                    "total_outstanding": round(float(r.total_outstanding or 0), 2),
                }
                for r in rows
            ]

    # ─── Cancel Purchase ──────────────────────────────────────────────────────

    def cancel_purchase(self, purchase_id: int, reason: str = None, cancelled_by: str = None) -> Purchase:
        with SessionLocal() as session:
            purchase = session.query(Purchase).filter(Purchase.purchase_id == purchase_id).first()
            if not purchase:
                raise PurchaseServiceError(f"Purchase {purchase_id} not found")
            if purchase.is_cancelled:
                raise PurchaseServiceError("Purchase is already cancelled")

            # Reverse stock
            product = (
                session.query(Product)
                .filter(Product.product_name == purchase.product_name)
                .first()
            )
            if product:
                product.stock_quantity = max(
                    0, (product.stock_quantity or 0) - float(purchase.quantity_received)
                )

            purchase.is_cancelled   = True
            purchase.status         = PurchaseStatus.CANCELLED
            purchase.cancel_reason  = reason
            purchase.updated_at     = datetime.now()

            session.commit()
            session.refresh(purchase)
            logger.info(f"Purchase cancelled: {purchase.purchase_no} by {cancelled_by}")
            return purchase