WITH sales AS (
    SELECT p.id, p.name, SUM(i.quantity * i.unit_price_cents) AS revenue_cents
    FROM products p JOIN order_items i ON i.product_id = p.id
    JOIN orders o ON o.id = i.order_id WHERE o.status = 'paid'
    GROUP BY p.id, p.name
)
SELECT id, name, revenue_cents, DENSE_RANK() OVER (ORDER BY revenue_cents DESC) AS sales_rank
FROM sales ORDER BY sales_rank, id;
