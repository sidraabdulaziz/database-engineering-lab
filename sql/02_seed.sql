INSERT INTO customers (id,email,name) VALUES
(1,'alex@example.test','Alex Morgan'),(2,'sam@example.test','Sam Lee'),(3,'jamie@example.test','Jamie Park');
INSERT INTO products (id,sku,name,price_cents,stock) VALUES
(1,'BAG-001','Canvas Bag',2500,12),(2,'MUG-001','Ceramic Mug',1200,4),(3,'NOTE-001','Notebook',800,0);
INSERT INTO orders (id,customer_id,status,created_at) VALUES
(1,1,'paid','2026-01-01 10:00:00'),(2,2,'placed','2026-01-02 10:00:00'),(3,1,'cancelled','2026-01-03 10:00:00');
INSERT INTO order_items (order_id,product_id,quantity,unit_price_cents) VALUES
(1,1,2,2500),(1,2,1,1200),(2,2,1,1200),(3,3,1,800);
-- Product stock is the current balance, not derived from these historical rows.
