from database.connection import engine
from app.sales.sales_model import Base as SalesBase
from app.payments.payment_model import Base as PaymentBase
from app.suppliers.supplier_model import Base as SupplierBase
from app.quotations.quotation_model import Base as QuoteBase
from app.purchase_orders.po_model import Base as POBase

SalesBase.metadata.create_all(bind=engine)
PaymentBase.metadata.create_all(bind=engine)
SupplierBase.metadata.create_all(bind=engine)
QuoteBase.metadata.create_all(bind=engine)
POBase.metadata.create_all(bind=engine)

print("Database synced successfully.")