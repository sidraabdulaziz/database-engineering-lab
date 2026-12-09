SELECT id, status, created_at FROM orders
WHERE customer_id = 1 AND status = 'paid'
ORDER BY created_at DESC, id DESC LIMIT 20;
