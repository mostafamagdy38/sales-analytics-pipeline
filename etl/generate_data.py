import os, random
import pandas as pd
from faker import Faker

fake = Faker()
Faker.seed(42)
random.seed(42)
os.makedirs("data", exist_ok=True)

customers = [
    {"customer_id": i, "name": fake.name(), "email": fake.email(),
     "city": fake.city(), "country": fake.country()}
    for i in range(1, 501)
]

categories = ["Electronics", "Clothing", "Home", "Books", "Sports"]
products = [
    {"product_id": i, "name": fake.catch_phrase(),
     "category": random.choice(categories),
     "price": round(random.uniform(5, 500), 2)}
    for i in range(1, 101)
]

orders = []
for i in range(1, 20001):
    p = random.choice(products)
    orders.append({
        "order_id": i,
        "customer_id": random.randint(1, 500),
        "product_id": p["product_id"],
        "order_date": fake.date_between(start_date="-2y", end_date="today"),
        "quantity": random.randint(1, 5),
        "unit_price": p["price"],
        "status": random.choices(
            ["Shipped", "Cancelled", "Returned", "Processing"],
            weights=[80, 8, 5, 7])[0],
    })

pd.DataFrame(customers).to_csv("data/customers.csv", index=False)
pd.DataFrame(products).to_csv("data/products.csv", index=False)
pd.DataFrame(orders).to_csv("data/orders.csv", index=False)
print("Done: 500 customers, 100 products, 20000 orders")