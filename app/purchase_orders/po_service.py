from contextlib import contextmanager
from datetime import datetime

from database.connection import SessionLocal
from app.purchase_orders.po_model import PurchaseOrder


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


class POService:

    def generate_po_no(self) -> str:
        with _session() as db:
            last = (
                db.query(PurchaseOrder)
                .order_by(PurchaseOrder.po_id.desc())
                .first()
            )
            if not last:
                return "PO-0001"
            try:
                num = int(last.po_no.split("-")[1])
            except (IndexError, ValueError):
                num = last.po_id
            return f"PO-{num + 1:04d}"

    def add_po(
        self,
        supplier_name: str,
        product_name: str,
        quantity: int,
        rate: float,
        gst_percent: float = 0.0,
        hsn_code: str = "",
        unit: str = "PCS",
        supplier_gstin: str = "",
        supplier_addr: str = "",
        supplier_mobile: str = "",
        delivery_date: datetime | None = None,
        remarks: str = "",
    ) -> PurchaseOrder:
        if not supplier_name or not supplier_name.strip():
            raise ValueError("Supplier name is required.")
        if not product_name or not product_name.strip():
            raise ValueError("Product name is required.")
        if quantity <= 0:
            raise ValueError("Quantity must be greater than zero.")
        if rate < 0:
            raise ValueError("Rate cannot be negative.")

        subtotal   = round(quantity * rate, 2)
        gst_amount = round(subtotal * gst_percent / 100, 2)
        total      = round(subtotal + gst_amount, 2)

        with _session() as db:
            po = PurchaseOrder(
                po_no           = self.generate_po_no(),
                supplier_name   = supplier_name.strip(),
                supplier_gstin  = supplier_gstin.strip() or None,
                supplier_addr   = supplier_addr.strip() or None,
                supplier_mobile = supplier_mobile.strip() or None,
                product_name    = product_name.strip(),
                hsn_code        = hsn_code.strip() or None,
                quantity        = quantity,
                unit            = unit or "PCS",
                rate            = rate,
                gst_percent     = gst_percent,
                gst_amount      = gst_amount,
                total_amount    = total,
                delivery_date   = delivery_date,
                remarks         = remarks.strip() or None,
                status          = "Draft",
            )
            db.add(po)
            db.flush()
            db.refresh(po)
            return po

    def get_all_pos(self) -> list[PurchaseOrder]:
        with _session() as db:
            return (
                db.query(PurchaseOrder)
                .order_by(PurchaseOrder.po_id.desc())
                .all()
            )

    def get_po_by_no(self, po_no: str) -> PurchaseOrder | None:
        with _session() as db:
            return (
                db.query(PurchaseOrder)
                .filter(PurchaseOrder.po_no == po_no)
                .first()
            )

    def get_po_by_id(self, po_id: int) -> PurchaseOrder | None:
        with _session() as db:
            return db.get(PurchaseOrder, po_id)

    def search_pos(self, keyword: str) -> list[PurchaseOrder]:
        with _session() as db:
            kw = f"%{keyword.strip()}%"
            return (
                db.query(PurchaseOrder)
                .filter(
                    PurchaseOrder.supplier_name.ilike(kw)
                    | PurchaseOrder.product_name.ilike(kw)
                    | PurchaseOrder.po_no.ilike(kw)
                    | PurchaseOrder.status.ilike(kw)
                )
                .order_by(PurchaseOrder.po_id.desc())
                .all()
            )

    def update_po(
        self,
        po_id: int,
        supplier_name: str,
        product_name: str,
        quantity: int,
        rate: float,
        gst_percent: float = 0.0,
        hsn_code: str = "",
        unit: str = "PCS",
        supplier_gstin: str = "",
        supplier_addr: str = "",
        supplier_mobile: str = "",
        delivery_date: datetime | None = None,
        remarks: str = "",
    ) -> PurchaseOrder:
        subtotal   = round(quantity * rate, 2)
        gst_amount = round(subtotal * gst_percent / 100, 2)
        total      = round(subtotal + gst_amount, 2)

        with _session() as db:
            po = db.get(PurchaseOrder, po_id)
            if not po:
                raise LookupError(f"PO ID {po_id} not found.")
            if po.status == "Received":
                raise ValueError("Cannot edit a Received PO.")

            po.supplier_name   = supplier_name.strip()
            po.supplier_gstin  = supplier_gstin.strip() or None
            po.supplier_addr   = supplier_addr.strip() or None
            po.supplier_mobile = supplier_mobile.strip() or None
            po.product_name    = product_name.strip()
            po.hsn_code        = hsn_code.strip() or None
            po.quantity        = quantity
            po.unit            = unit or "PCS"
            po.rate            = rate
            po.gst_percent     = gst_percent
            po.gst_amount      = gst_amount
            po.total_amount    = total
            po.delivery_date   = delivery_date
            po.remarks         = remarks.strip() or None
            return po

    def delete_po(self, po_no: str) -> None:
        with _session() as db:
            po = (
                db.query(PurchaseOrder)
                .filter(PurchaseOrder.po_no == po_no)
                .first()
            )
            if not po:
                raise LookupError(f"PO {po_no} not found.")
            if po.status == "Received":
                raise ValueError("Cannot delete a Received PO.")
            db.delete(po)

    def convert_to_purchase(self, po_no: str) -> None:
        with _session() as db:
            po = (
                db.query(PurchaseOrder)
                .filter(PurchaseOrder.po_no == po_no)
                .first()
            )
            if not po:
                raise LookupError(f"PO {po_no} not found.")
            if po.status == "Received":
                raise ValueError("PO already converted.")
            po.status = "Received"

    def update_status(self, po_no: str, status: str) -> None:
        valid = {"Draft", "Sent", "Received", "Cancelled"}
        if status not in valid:
            raise ValueError(f"Status must be one of: {valid}")
        with _session() as db:
            po = (
                db.query(PurchaseOrder)
                .filter(PurchaseOrder.po_no == po_no)
                .first()
            )
            if not po:
                raise LookupError(f"PO {po_no} not found.")
            po.status = status