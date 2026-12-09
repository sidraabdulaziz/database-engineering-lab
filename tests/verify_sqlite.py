from pathlib import Path
import sqlite3
import unittest

ROOT = Path(__file__).resolve().parents[1] / 'sql'

def sql(name):
    return (ROOT / (name + '.sql')).read_text(encoding='utf-8')

def setup():
    db = sqlite3.connect(':memory:')
    for name in ('sqlite/01_schema', '02_seed'):
        db.executescript(sql(name))
    return db

def place(db, customer_id, lines):
    # Mirrors the PDO transaction using the same SQL files, not the PHP runtime.
    with db:
        prices = {}
        for pid, qty in sorted(lines.items()):
            cur = db.execute(sql('reserve-stock'), dict(product_id=pid, quantity=qty, minimum_stock=qty))
            if cur.rowcount != 1:
                raise ValueError('Insufficient stock')
            prices[pid] = db.execute(sql('read-price'), dict(product_id=pid)).fetchone()[0]
        oid = db.execute(sql('create-order'), dict(customer_id=customer_id)).lastrowid
        for pid, qty in lines.items():
            db.execute(sql('create-item'), dict(order_id=oid, product_id=pid, quantity=qty, unit_price_cents=prices[pid]))
        return oid

class DatabaseTests(unittest.TestCase):
    def setUp(self): self.db = setup()
    def tearDown(self): self.db.close()
    def query(self, name): return self.db.execute(sql('queries/' + name)).fetchall()
    def stock(self): return self.db.execute('SELECT stock FROM products WHERE id=1').fetchone()[0]
    def count(self): return self.db.execute('SELECT COUNT(*) FROM orders').fetchone()[0]
    def test_reports(self):
        self.assertEqual(self.query('customer-order-history'), [(1,'paid','2026-01-01 10:00:00')])
        self.assertEqual(self.query('customer-lifetime-value'), [(1,'Alex Morgan',6200),(2,'Sam Lee',0),(3,'Jamie Park',0)])
        self.assertEqual(self.query('product-revenue-ranking'), [(1,'Canvas Bag',5000,1),(2,'Ceramic Mug',1200,2)])
        self.assertEqual([r[0] for r in self.query('low-stock')], [3,2])
        self.assertEqual(self.query('order-totals'), [(1,'paid',6200),(2,'placed',1200),(3,'cancelled',800)])
    def test_integrity(self):
        for statement in ["UPDATE products SET stock=-1 WHERE id=1", "INSERT INTO orders(customer_id,status) VALUES(999,'placed')", "UPDATE orders SET status='invalid' WHERE id=1", "INSERT INTO customers(email,name) VALUES('alex@example.test','Duplicate')", "UPDATE order_items SET quantity=0 WHERE order_id=1"]:
            with self.subTest(statement=statement), self.assertRaises(sqlite3.IntegrityError):
                with self.db: self.db.execute(statement)
    def test_transaction_success(self):
        oid = place(self.db,1,{1:2,2:1})
        self.assertEqual(self.stock(),10)
        self.assertEqual(self.db.execute('SELECT product_id, quantity, unit_price_cents FROM order_items WHERE order_id=? ORDER BY product_id',(oid,)).fetchall(),[(1,2,2500),(2,1,1200)])
        self.assertEqual(self.count(),4)
    def test_partial_reservation_rollback(self):
        with self.assertRaises(ValueError): place(self.db,1,{1:1,3:1})
        self.assertEqual(self.stock(),12); self.assertEqual(self.count(),3)
    def test_foreign_key_rollback(self):
        with self.assertRaises(sqlite3.IntegrityError): place(self.db,999,{1:1})
        self.assertEqual(self.stock(),12); self.assertEqual(self.count(),3)
    def test_query_plan(self):
        with self.db:
            self.db.executemany('INSERT INTO orders(customer_id,status,created_at) VALUES(?,?,?)', ((1+i%3,'paid' if i%5==0 else 'placed', f'2026-02-{1+i%28:02} 00:00:00') for i in range(20000)))
        q=sql('queries/customer-order-history')
        expected=self.db.execute(q).fetchall()
        before='; '.join(r[3] for r in self.db.execute('EXPLAIN QUERY PLAN '+q))
        self.db.executescript(sql('03_indexes'))
        self.db.execute('ANALYZE')
        after='; '.join(r[3] for r in self.db.execute('EXPLAIN QUERY PLAN '+q))
        self.assertEqual(self.db.execute(q).fetchall(),expected)
        self.assertIn('idx_orders_customer_status_date',after)
        self.assertIn('SCAN orders',before)
        self.assertNotIn('TEMP B-TREE',after)
        print('\nBefore:',before,'\nAfter: ',after)

if __name__ == '__main__': unittest.main(verbosity=2)
