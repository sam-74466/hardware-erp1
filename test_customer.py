from app.customers.customer_service import CustomerService

service = CustomerService()

service.add_customer(
    "Sam Pawar",
    "9876543210",
    "",
    "Nagpur"
)

print("Customer Added Successfully")