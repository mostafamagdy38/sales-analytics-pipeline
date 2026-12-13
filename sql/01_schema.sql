CREATE TABLE IF NOT EXISTS dim_customer (
  customer_key SERIAL PRIMARY KEY,
  customer_id  INT UNIQUE,
  name TEXT, email TEXT, city TEXT, country TEXT
);

CREATE TABLE IF NOT EXISTS dim_product (
  product_key SERIAL PRIMARY KEY,
  product_id  INT UNIQUE,
  name TEXT, category TEXT, price NUMERIC(10,2)
);

CREATE TABLE IF NOT EXISTS dim_date (
  date_key INT PRIMARY KEY,
  full_date DATE,
  year INT, quarter INT, month INT, month_name TEXT,
  day INT, day_name TEXT
);

CREATE TABLE IF NOT EXISTS fact_orders (
  order_id INT PRIMARY KEY,
  customer_key INT REFERENCES dim_customer(customer_key),
  product_key  INT REFERENCES dim_product(product_key),
  date_key     INT REFERENCES dim_date(date_key),
  quantity INT,
  unit_price NUMERIC(10,2),
  total_amount NUMERIC(12,2),
  status TEXT
);