<?php
declare(strict_types=1);

final class OrderService
{
    public function __construct(private PDO $db)
    {
        $this->db->setAttribute(PDO::ATTR_ERRMODE, PDO::ERRMODE_EXCEPTION);
        if ($this->db->getAttribute(PDO::ATTR_DRIVER_NAME) === 'sqlite') {
            $this->db->exec('PRAGMA foreign_keys = ON');
            $this->db->exec('PRAGMA busy_timeout = 5000');
        }
    }

    /** Place one order with one or more product lines; amounts are integer cents. */
    public function place(int $customerId, array $lines): int
    {
        if ($customerId < 1 || !$lines) {
            throw new InvalidArgumentException('Customer and items are required.');
        }
        // Input is a map: product ID => quantity. Stable lock order reduces deadlocks.
        foreach ($lines as $id => $quantity) {
            if (!is_int($id) || $id < 1 || !is_int($quantity) || $quantity < 1 || $quantity > 1000) {
                throw new InvalidArgumentException('Invalid product or quantity.');
            }
        }
        ksort($lines, SORT_NUMERIC);
        $this->db->beginTransaction();
        try {
            $reserve = $this->statement('reserve-stock');
            $price = $this->statement('read-price');
            $prices = [];
            foreach ($lines as $id => $quantity) {
                $reserve->execute(['quantity' => $quantity, 'minimum_stock' => $quantity, 'product_id' => $id]);
                if ($reserve->rowCount() !== 1) {
                    throw new DomainException('Product unavailable or insufficient stock: ' . $id);
                }
                $price->execute(['product_id' => $id]);
                $prices[$id] = (int) $price->fetchColumn();
                $price->closeCursor();
            }
            $order = $this->statement('create-order');
            $order->execute(['customer_id' => $customerId]);
            $orderId = (int) $this->db->lastInsertId();
            $item = $this->statement('create-item');
            foreach ($lines as $id => $quantity) {
                $item->execute(['order_id' => $orderId, 'product_id' => $id, 'quantity' => $quantity, 'unit_price_cents' => $prices[$id]]);
            }
            $this->db->commit();
            return $orderId;
        } catch (Throwable $error) {
            if ($this->db->inTransaction()) {
                $this->db->rollBack();
            }
            throw $error;
        }
    }

    private function statement(string $name): PDOStatement
    {
        $sql = file_get_contents(__DIR__ . '/../sql/' . $name . '.sql');
        if ($sql === false) {
            throw new RuntimeException('SQL file missing: ' . $name);
        }
        return $this->db->prepare($sql);
    }
}
