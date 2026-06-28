from sqlalchemy import (
    Column, Integer, String, Numeric, DateTime,
    Enum, Text, ForeignKey, Boolean, Index
)
from sqlalchemy.orm import declarative_base, relationship
from sqlalchemy.sql import func
from datetime import datetime
import enum

Base = declarative_base()


class PaymentMode(enum.Enum):
    CASH        = "Cash"
    BANK        = "Bank Transfer"
    CHEQUE      = "Cheque"
    UPI         = "UPI"
    CREDIT      = "Credit"
    ADVANCE     = "Advance"


class PaymentStatus(enum.Enum):
    PENDING     = "Pending"
    PARTIAL     = "Partial"
    PAID        = "Paid"
    OVERDUE     = "Overdue"
    CANCELLED   = "Cancelled"


class PurchaseStatus(enum.Enum):
    DRAFT       = "Draft"
    CONFIRMED   = "Confirmed"
    RECEIVED    = "Received"
    PARTIAL     = "Partial Received"
    CANCELLED   = "Cancelled"
    RETURNED    = "Returned"


class Purchase(Base):

    __tablename__ = "purchases"

    # ─── Primary Key ──────────────────────────────────────────────
    purchase_id         = Column(Integer, primary_key=True, autoincrement=True)
    purchase_no         = Column(String(30), unique=True, nullable=False, index=True)
    reference_no        = Column(String(50), nullable=True)          # Supplier invoice/ref no

    # ─── Dates ────────────────────────────────────────────────────
    purchase_date       = Column(DateTime, default=datetime.now, nullable=False)
    expected_delivery   = Column(DateTime, nullable=True)
    received_date       = Column(DateTime, nullable=True)
    due_date            = Column(DateTime, nullable=True)            # Payment due date
    created_at          = Column(DateTime, server_default=func.now())
    updated_at          = Column(DateTime, onupdate=func.now())

    # ─── Supplier Info ────────────────────────────────────────────
    supplier_id         = Column(Integer, nullable=True)             # FK if suppliers table exists
    supplier_name       = Column(String(150), nullable=False)
    supplier_gst        = Column(String(20), nullable=True)
    supplier_phone      = Column(String(20), nullable=True)
    supplier_email      = Column(String(100), nullable=True)
    supplier_address    = Column(Text, nullable=True)

    # ─── Product Info ─────────────────────────────────────────────
    product_id          = Column(Integer, nullable=True)             # FK if products table exists
    product_name        = Column(String(150), nullable=False)
    product_code        = Column(String(50), nullable=True)          # SKU / Item code
    unit                = Column(String(20), nullable=True)          # pcs, kg, ltr, box, etc.
    quantity_ordered    = Column(Numeric(10, 3), nullable=False)
    quantity_received   = Column(Numeric(10, 3), default=0)
    quantity_returned   = Column(Numeric(10, 3), default=0)
    rate                = Column(Numeric(12, 2), nullable=False)

    # ─── GST / Tax Breakdown ──────────────────────────────────────
    gst_percent         = Column(Numeric(5, 2), default=0)
    cgst_percent        = Column(Numeric(5, 2), default=0)
    sgst_percent        = Column(Numeric(5, 2), default=0)
    igst_percent        = Column(Numeric(5, 2), default=0)
    cgst_amount         = Column(Numeric(12, 2), default=0)
    sgst_amount         = Column(Numeric(12, 2), default=0)
    igst_amount         = Column(Numeric(12, 2), default=0)
    tds_percent         = Column(Numeric(5, 2), default=0)
    tds_amount          = Column(Numeric(12, 2), default=0)

    # ─── Pricing ──────────────────────────────────────────────────
    discount_percent    = Column(Numeric(5, 2), default=0)
    discount_amount     = Column(Numeric(12, 2), default=0)
    subtotal            = Column(Numeric(12, 2), nullable=False)
    gst_amount          = Column(Numeric(12, 2), default=0)
    other_charges       = Column(Numeric(12, 2), default=0)          # freight, handling, etc.
    round_off           = Column(Numeric(5, 2), default=0)
    total_amount        = Column(Numeric(12, 2), nullable=False)
    amount_paid         = Column(Numeric(12, 2), default=0)
    balance_due         = Column(Numeric(12, 2), default=0)

    # ─── Payment ──────────────────────────────────────────────────
    payment_mode        = Column(Enum(PaymentMode), nullable=False)
    payment_status      = Column(Enum(PaymentStatus), default=PaymentStatus.PENDING)
    payment_reference   = Column(String(100), nullable=True)         # UTR / cheque no
    payment_date        = Column(DateTime, nullable=True)
    bank_name           = Column(String(100), nullable=True)

    # ─── Status & Workflow ────────────────────────────────────────
    status              = Column(Enum(PurchaseStatus), default=PurchaseStatus.DRAFT)
    is_gst_inclusive    = Column(Boolean, default=False)
    is_interstate       = Column(Boolean, default=False)             # IGST vs CGST+SGST
    is_cancelled        = Column(Boolean, default=False)
    cancel_reason       = Column(Text, nullable=True)

    # ─── Internal Tracking ────────────────────────────────────────
    warehouse_location  = Column(String(100), nullable=True)
    notes               = Column(Text, nullable=True)
    internal_notes      = Column(Text, nullable=True)
    created_by          = Column(String(100), nullable=True)         # User who created
    approved_by         = Column(String(100), nullable=True)         # User who approved
    financial_year      = Column(String(10), nullable=True)          # e.g. "2025-26"

    # ─── Indexes ──────────────────────────────────────────────────
    __table_args__ = (
        Index("idx_purchase_supplier",      "supplier_name"),
        Index("idx_purchase_product",       "product_name"),
        Index("idx_purchase_date",          "purchase_date"),
        Index("idx_purchase_status",        "status"),
        Index("idx_purchase_payment_status","payment_status"),
        Index("idx_purchase_financial_year","financial_year"),
    )

    # ─── Helpers ──────────────────────────────────────────────────
    def __repr__(self):
        return f"<Purchase {self.purchase_no} | {self.supplier_name} | ₹{self.total_amount}>"

    @property
    def is_fully_received(self):
        return self.quantity_received >= self.quantity_ordered

    @property
    def is_overdue(self):
        if self.due_date and self.payment_status != PaymentStatus.PAID:
            return datetime.now() > self.due_date
        return False

    @property
    def pending_quantity(self):
        return self.quantity_ordered - self.quantity_received - self.quantity_returned

    @property
    def effective_rate(self):
        """Rate after discount."""
        return self.rate - (self.discount_amount / self.quantity_ordered if self.quantity_ordered else 0)