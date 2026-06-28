from database.connection import engine

from app.customers.customer_model import Base as CustomerBase
from app.products.product_model import Base as ProductBase
from app.sales.sale_model import Base as SaleBase


def create_all_tables():

    try:
        # ✅ Fixed: create all tables, not just sales
        CustomerBase.metadata.create_all(bind=engine)
        print("✅ Customers table created successfully")

        ProductBase.metadata.create_all(bind=engine)
        print("✅ Products table created successfully")

        SaleBase.metadata.create_all(bind=engine)
        print("✅ Sales table created successfully")

        print("\n✅ All tables created successfully!")

    except Exception as e:
        print(f"❌ Error creating tables: {e}")


if __name__ == "__main__":
    create_all_tables()