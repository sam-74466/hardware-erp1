from sqlalchemy import Column, Integer, String, Text, Boolean, Numeric
from sqlalchemy.orm import declarative_base

Base = declarative_base()


class Setting(Base):
    __tablename__ = "settings"

    setting_id         = Column(Integer, primary_key=True)

    # ── Company Info ──────────────────────────────────────────────────────────
    company_name       = Column(String(200), default="Pawar Hardware")
    company_address    = Column(Text,        default="Nanded City, Pune, Maharashtra – 411041")
    company_phone      = Column(String(20),  default="")
    company_email      = Column(String(100), default="")
    company_gst        = Column(String(30),  default="")
    company_website    = Column(String(150), default="")

    # ── Admin / Security ──────────────────────────────────────────────────────
    admin_id           = Column(String(50),  default="admin")
    admin_password     = Column(String(100), default="admin123")
    pin_lock_enabled   = Column(Boolean,     default=False)
    app_pin            = Column(String(10),  default="")

    # ── Invoice / Print ───────────────────────────────────────────────────────
    invoice_prefix     = Column(String(10),  default="INV")
    quotation_prefix   = Column(String(10),  default="QT")
    invoice_footer     = Column(Text,        default="Thank you for your business!")
    terms_conditions   = Column(Text,        default="Goods once sold will not be taken back.")
    show_gst_breakdown = Column(Boolean,     default=True)
    show_logo_on_print = Column(Boolean,     default=True)

    # ── Finance Defaults ──────────────────────────────────────────────────────
    default_gst_percent  = Column(Numeric(5, 2), default=18.00)
    default_payment_mode = Column(String(20),    default="Cash")
    currency_symbol      = Column(String(5),     default="₹")

    # ── Inventory ─────────────────────────────────────────────────────────────
    low_stock_threshold  = Column(Integer, default=10)
    enable_stock_alerts  = Column(Boolean, default=True)

    # ── Loyalty ───────────────────────────────────────────────────────────────
    loyalty_points_per_1000 = Column(Integer, default=1)
    loyalty_min_redeem      = Column(Integer, default=100)

    def __repr__(self):
        return f"<Setting company={self.company_name}>"