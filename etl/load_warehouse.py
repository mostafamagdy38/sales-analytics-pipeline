import os
import pandas as pd
from sqlalchemy import create_engine, text

engine = create_engine(os.getenv(
    "DB_URL", "postgresql+psycopg2://dw_user:dw_pass@localhost:5433/warehouse"))

# Extract
customers = pd.read_csv("data/customers.csv")
products = pd.read_csv("data/products.csv")
orders = pd.read_csv("data/orders.csv", parse_dates=["order_date"])

# Transform: dim_date
dates = pd.DataFrame({"full_date": pd.date_range(
    orders.order_date.min(), orders.order_date.max())})
dates["date_key"] = dates.full_date.dt.strftime("%Y%m%d").astype(int)
dates["year"] = dates.full_date.dt.year
dates["quarter"] = dates.full_date.dt.quarter
dates["month"] = dates.full_date.dt.month
dates["month_name"] = dates.full_date.dt.month_name()
dates["day"] = dates.full_date.dt.day
dates["day_name"] = dates.full_date.dt.day_name()

# Load: نفضّي الأول عشان نقدر نشغّل السكريبت أكتر من مرة
with engine.begin() as conn:
    conn.execute(text(
        "TRUNCATE fact_orders, dim_customer, dim_product, dim_date "
        "RESTART IDENTITY CASCADE"))

customers.to_sql("dim_customer", engine, if_exists="append", index=False)
products.to_sql("dim_product", engine, if_exists="append", index=False)
dates.to_sql("dim_date", engine, if_exists="append", index=False)

# Transform: نجيب الـ surrogate keys ونبني الـ fact
cust = pd.read_sql("SELECT customer_key, customer_id FROM dim_customer", engine)
prod = pd.read_sql("SELECT product_key, product_id FROM dim_product", engine)

fact = orders.merge(cust, on="customer_id").merge(prod, on="product_id")
fact["date_key"] = fact.order_date.dt.strftime("%Y%m%d").astype(int)
fact["total_amount"] = fact.quantity * fact.unit_price

fact[["order_id", "customer_key", "product_key", "date_key",
      "quantity", "unit_price", "total_amount", "status"]].to_sql(
    "fact_orders", engine, if_exists="append", index=False,
    method="multi", chunksize=1000)

print("Loaded", len(fact), "orders")