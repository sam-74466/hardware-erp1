from database.connection import SessionLocal
from app.products.product_model import Product


class ProductService:

    def add_product(
        self,
        product_name,
        category,
        brand,
        hsn_code,
        gst_percent,
        purchase_price,
        selling_price,
        stock_quantity
    ):

        session = SessionLocal()

        product = Product(
            product_name=product_name,
            category=category,
            brand=brand,
            hsn_code=hsn_code,
            gst_percent=gst_percent,
            purchase_price=purchase_price,
            selling_price=selling_price,
            stock_quantity=stock_quantity
        )

        session.add(product)
        session.commit()
        session.close()

    def get_all_products(self):

        session = SessionLocal()

        products = session.query(Product).order_by(
            Product.product_id.desc()
        ).all()

        session.close()

        return products

    def get_product_by_id(self, product_id):

        session = SessionLocal()

        product = session.get(
            Product,
            product_id
        )

        session.close()

        return product

    def update_product(
        self,
        product_id,
        product_name,
        category,
        brand,
        hsn_code,
        gst_percent,
        purchase_price,
        selling_price,
        stock_quantity
    ):

        session = SessionLocal()

        product = session.get(
            Product,
            product_id
        )

        if product:

            product.product_name = product_name
            product.category = category
            product.brand = brand
            product.hsn_code = hsn_code
            product.gst_percent = gst_percent
            product.purchase_price = purchase_price
            product.selling_price = selling_price
            product.stock_quantity = stock_quantity

            session.commit()

        session.close()

    def delete_product(
        self,
        product_id
    ):

        session = SessionLocal()

        product = session.get(
            Product,
            product_id
        )

        if product:

            session.delete(product)

            session.commit()

        session.close()