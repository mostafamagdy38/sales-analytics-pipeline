CREATE OR REPLACE VIEW vw_sales AS
SELECT
  f.order_id, d.full_date, d.year, d.month, d.month_name,
  c.country, c.city, p.category, p.name AS product_name,
  f.quantity, f.total_amount, f.status
FROM fact_orders f
JOIN dim_customer c USING (customer_key)
JOIN dim_product  p USING (product_key)
JOIN dim_date     d USING (date_key);