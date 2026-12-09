CREATE INDEX idx_orders_customer_status_date ON orders(customer_id, status, created_at, id);
CREATE INDEX idx_items_product ON order_items(product_id);
