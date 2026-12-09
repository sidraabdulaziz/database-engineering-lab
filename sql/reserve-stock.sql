UPDATE products SET stock = stock - :quantity WHERE id = :product_id AND stock >= :minimum_stock;
