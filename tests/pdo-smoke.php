<?php
declare(strict_types=1);
require __DIR__ . '/../src/OrderService.php';
if (!in_array('sqlite', PDO::getAvailableDrivers(), true)) {
    fwrite(STDERR, "PDO SQLite is required for this test.\n");
    exit(2);
}
$db = new PDO('sqlite::memory:');
$service = new OrderService($db);
foreach (['sqlite/01_schema', '02_seed', '03_indexes'] as $file) {
    $db->exec(file_get_contents(__DIR__ . '/../sql/' . $file . '.sql'));
}
function check(bool $ok, string $label): void {
    if (!$ok) { throw new RuntimeException($label); }
    echo "OK: $label\n";
}
function stock(PDO $db): int { return (int) $db->query('SELECT stock FROM products WHERE id=1')->fetchColumn(); }
$id = $service->place(1, [1 => 2, 2 => 1]);
check(stock($db) === 10, 'Stock updated');
check((int) $db->query('SELECT COUNT(*) FROM order_items WHERE order_id=' . $id)->fetchColumn() === 2, 'Two items persisted');
try { $service->place(1, [1 => 1, 3 => 1]); throw new RuntimeException('Expected rejection'); }
catch (DomainException) { check(stock($db) === 10, 'Partial reservation rolled back'); }
try { $service->place(999, [1 => 1]); throw new RuntimeException('Expected FK rejection'); }
catch (PDOException) { check(stock($db) === 10, 'Foreign-key failure rolled back'); }
