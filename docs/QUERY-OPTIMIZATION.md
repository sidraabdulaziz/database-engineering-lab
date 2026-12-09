# Query Optimization

## Case: Customer order history

A frequent query filters by customer and order status, sorts by newest creation date and ID, and returns a limited set of rows. A composite index matches the equality predicates followed by the ordering columns.

```sql
SELECT id, status, created_at FROM orders
WHERE customer_id = 1 AND status = 'paid'
ORDER BY created_at DESC, id DESC LIMIT 20;
```

```sql
CREATE INDEX idx_orders_customer_status_date
ON orders(customer_id, status, created_at, id);
```

## Inspect the query plan

SQLite:

```sql
EXPLAIN QUERY PLAN
SELECT id, status, created_at FROM orders
WHERE customer_id = 1 AND status = 'paid'
ORDER BY created_at DESC, id DESC LIMIT 20;
```

MySQL:

```sql
EXPLAIN
SELECT id, status, created_at FROM orders
WHERE customer_id = 1 AND status = 'paid'
ORDER BY created_at DESC, id DESC LIMIT 20;
```

The SQLite verification script adds 20,000 synthetic orders, compares results before and after adding indexes, and checks the plan. In the local SQLite 3.46.1 run, the unindexed plan scanned orders and used a temporary B-tree for sorting. The indexed plan used a covering index for customer ID and status without that temporary sort. Both returned identical rows.

MySQL may choose a different plan because of engine behavior, statistics and foreign-key indexes. Its plan has not been measured here. This is a query-plan comparison, not a latency or throughput benchmark.

## Trade-offs

Indexes consume storage and increase write maintenance. The primary key on order items supports order-based lookups; a separate product index supports reverse lookups. Measure actual workloads before adding more indexes. MySQL may already create supporting foreign-key indexes, so review `SHOW INDEX FROM orders` and `SHOW INDEX FROM order_items` when adapting the schema.
