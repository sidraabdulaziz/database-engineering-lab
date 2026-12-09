# Database Design

## Model and invariants

- Customer email and product SKU are unique identifiers; surrogate numeric IDs are used for relationships.
- Each order belongs to one customer. Each item belongs to one order and one product. A composite primary key prevents duplicate product lines within an order.
- Product stock is a current balance, not a sum reconstructed from the sample order history.
- Each item stores an integer-cent price snapshot. Changing a product price must not rewrite existing order totals.
- Paid-order analytics exclude placed and cancelled orders. The sample data includes one of each.
- Foreign keys disallow orphaned records. MySQL uses explicit InnoDB foreign keys; SQLite requires `PRAGMA foreign_keys = ON` for each connection.
- MySQL 8.0.16+ is targeted because earlier releases do not enforce CHECK constraints. SQLite uses type affinity rather than strict typing; the PHP service validates integer quantities. Direct writes should follow the schema's intended types.

## Atomic order creation

`OrderService::place($customerId, $lines)` expects a map of product ID to positive integer quantity. It begins a transaction, reserves each product with a guarded update, reads the purchase price, creates an order and inserts its items. A failed reservation or foreign-key violation rolls back all changes. The service expects an idle connection, not an already active transaction.

The guard is `stock >= :minimum_stock`. An update affecting no rows means the product does not exist or has insufficient stock. The service rejects the entire order rather than persisting partially reserved items. Prepared statements bind all external identifiers and quantities. Consistent product ordering reduces, but does not eliminate, deadlock risks. Callers should handle database contention and use a bounded retry policy where appropriate.

## Scope boundaries

The project demonstrates a database workflow. It does not implement authentication, payment processing, order cancellation/restocking, idempotency, production migration management or high-concurrency benchmarking. MySQL and PHP PDO integration need runtime verification; the Python SQLite checks exercise shared SQL rather than executing the PHP class.
