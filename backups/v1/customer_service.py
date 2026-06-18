from database.connection import SessionLocal
from app.customers.customer_model import Customer


class CustomerService:

    def add_customer(
        self,
        name,
        mobile,
        gst_number,
        address
    ):

        session = SessionLocal()

        customer = Customer(
            name=name,
            mobile=mobile,
            gst_number=gst_number,
            address=address
        )

        session.add(customer)

        session.commit()

        session.close()

    def get_all_customers(self):

        session = SessionLocal()

        customers = session.query(Customer).all()

        session.close()

        return customers

    def delete_customer(self, customer_id):

        session = SessionLocal()

        customer = session.get(
            Customer,
            customer_id
        )

        if customer:

            session.delete(customer)

            session.commit()

        session.close()

    def update_customer(
        self,
        customer_id,
        name,
        mobile,
        gst_number,
        address
    ):

        session = SessionLocal()

        customer = session.get(
            Customer,
            customer_id
        )

        if customer:

            customer.name = name

            customer.mobile = mobile

            customer.gst_number = gst_number

            customer.address = address

            session.commit()

        session.close()