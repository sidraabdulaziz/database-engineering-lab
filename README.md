<h1 align="center">Database Engineering Lab</h1>

<p align="center"><strong>Relational Database Design & SQL Performance</strong></p>
<p align="center">MySQL · SQLite · SQL · PHP PDO</p>
<p align="center"><a href="sql/queries">Explore SQL Queries</a> · <a href="src/OrderService.php">Transaction Service</a> · <a href="docs/DATABASE-DESIGN.md">Database Design</a></p>

---

## Project Overview

A practical database engineering project built around a sample order and inventory system. It demonstrates relational modeling, analytical queries, indexing, transactional consistency and parameterized database access using synthetic business data.

## Database Architecture

| Entity | Responsibility |
| :--- | :--- |
| Customers | Customer identity and unique email addresses |
| Products | SKU, current price and available stock |
| Orders | Customer relationship, order status and creation date |
| Order items | Product quantities and historical purchase prices |

```mermaid
erDiagram
    CUSTOMERS ||--o{ ORDERS : places
    ORDERS ||--o{ ORDER_ITEMS : contains
    PRODUCTS ||--o{ ORDER_ITEMS : references
```

The relational structure separates product information from transaction history. Primary keys, foreign keys, unique constraints and validation checks enforce core data rules. Prices are represented as integer cents to avoid floating-point rounding errors.

## SQL Query Library

| Query | Technical focus |
| :--- | :--- |
| [Customer order history](sql/queries/customer-order-history.sql) | Filtering, sorting and composite indexes |
| [Customer lifetime value](sql/queries/customer-lifetime-value.sql) | LEFT JOIN, aggregation and zero-value reporting |
| [Product revenue ranking](sql/queries/product-revenue-ranking.sql) | Common table expressions and window functions |
| [Low-stock products](sql/queries/low-stock.sql) | Inventory filtering and ordering |
| [Order totals](sql/queries/order-totals.sql) | Relational joins and historical price calculations |

## Query Optimization

The customer order history query uses a composite index on customer ID, order status, creation date and order ID. This supports the filtering and ordering pattern without introducing unnecessary indexes across every column.

```sql
CREATE INDEX idx_orders_customer_status_date
ON orders(customer_id, status, created_at, id);
```

[Read the query optimization case study](docs/QUERY-OPTIMIZATION.md) for query-plan commands and indexing trade-offs.

## Transactions & Data Integrity

The [PHP PDO order service](src/OrderService.php) groups stock reservations, order creation and item insertion into a single transaction. Stock is reserved through a conditional update, which avoids the unsafe pattern of checking stock and decrementing it in separate operations.

- Parameterized statements separate data from SQL.
- Product IDs are processed in a consistent order to reduce lock-order conflicts.
- Insufficient stock or a failed insert triggers transaction rollback.
- Each order item preserves its purchase price independently of future price changes.

## Repository Structure

| Resource | Description |
| :--- | :--- |
| [sql/mysql](sql/mysql) | MySQL schema using InnoDB |
| [sql/sqlite](sql/sqlite) | SQLite schema with foreign-key enforcement |
| [sql/02_seed.sql](sql/02_seed.sql) | Shared demonstration data |
| [sql/03_indexes.sql](sql/03_indexes.sql) | Index definitions |
| [sql/queries](sql/queries) | Analytical SQL examples |
| [src/OrderService.php](src/OrderService.php) | PDO transaction implementation |
| [tests](tests) | SQL verification and PDO smoke test |
| [docs](docs) | Technical design and optimization notes |

## Getting Started

**Clone the repository**

```bash
git clone https://github.com/sidraabdulaziz/database-engineering-lab.git
cd database-engineering-lab
```

**SQLite** — run the SQL examples and integrity checks with Python 3.10+ (SQLite 3.25+ for window functions):

```bash
python tests/verify_sqlite.py
```

**MySQL** — use a fresh database on MySQL 8.0.16+ and import the schema, seed data and indexes in order:

```bash
mysql -u root -p -e "CREATE DATABASE database_engineering_lab;"
mysql -u root -p database_engineering_lab < sql/mysql/01_schema.sql
mysql -u root -p database_engineering_lab < sql/02_seed.sql
mysql -u root -p database_engineering_lab < sql/03_indexes.sql
```

These commands are intended for a shell supporting input redirection, such as Command Prompt or Bash. Use a dedicated local demo database, not production data.

**PHP PDO** — with PHP 8.2+ and PDO SQLite installed, run `php tests/pdo-smoke.php` to exercise the transaction service. The MySQL variant requires PDO MySQL.

The SQLite SQL workflow has been exercised locally. The MySQL schema and PHP PDO runtime still require verification in an environment with their respective database drivers and server. This is a technical demonstration, not a production-ready order management system.

---

<h2 align="center">Let's Work Together</h2>
<p align="center">PHP Development · Database Engineering · Backend Solutions</p>
<p align="center"><strong><a href="https://www.fiverr.com/s/jyo2807">Hire me on Fiverr</a> · <a href="https://www.linkedin.com/in/sidra-abdul-aziz/">Connect on LinkedIn</a></strong></p>
<p align="center">Developed by <a href="https://github.com/sidraabdulaziz">Sidra Aziz</a></p>
