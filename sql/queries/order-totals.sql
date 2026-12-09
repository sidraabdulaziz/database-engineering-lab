SELECT o.id, o.status, COALESCE(SUM(i.quantity * i.unit_price_cents), 0) AS total_cents
FROM orders o LEFT JOIN order_items i ON i.order_id = o.id
GROUP BY o.id, o.status ORDER BY o.id;
