SELECT c.id, c.name, COALESCE(SUM(i.quantity * i.unit_price_cents), 0) AS paid_total_cents
FROM customers c LEFT JOIN orders o ON o.customer_id = c.id AND o.status = 'paid'
LEFT JOIN order_items i ON i.order_id = o.id
GROUP BY c.id, c.name ORDER BY paid_total_cents DESC, c.id;
