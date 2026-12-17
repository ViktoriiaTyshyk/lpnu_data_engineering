import psycopg2
from config import DB_CONFIG

conn = psycopg2.connect(**DB_CONFIG)
cur = conn.cursor()

# ---------- SELECT ----------
cur.execute("""
    SELECT b.title, a.name, b.price
    FROM books b JOIN authors a ON a.author_id = b.author_id
    WHERE b.price > %s
    ORDER BY b.price DESC LIMIT 5
""", (500,))
print("Топ-5 найдорожчих книг:")
for row in cur.fetchall():
    print("  ", row)

cur.execute("""
    SELECT c.name, ROUND(SUM(oi.quantity * oi.unit_price), 2) AS revenue
    FROM order_items oi
    JOIN orders o     ON o.order_id = oi.order_id
    JOIN books b      ON b.book_id = oi.book_id
    JOIN categories c ON c.category_id = b.category_id
    WHERE o.status <> 'cancelled'
    GROUP BY c.name
    ORDER BY revenue DESC
""")
print("\nВиручка за категоріями:")
for row in cur.fetchall():
    print("  ", row)

cur.execute("""
    SELECT cu.name, COUNT(DISTINCT o.order_id) AS orders,
           ROUND(SUM(oi.quantity * oi.unit_price), 2) AS spent
    FROM customers cu
    JOIN orders o       ON o.customer_id = cu.customer_id
    JOIN order_items oi ON oi.order_id = o.order_id
    WHERE o.status <> 'cancelled'
    GROUP BY cu.name
    ORDER BY spent DESC LIMIT 3
""")
print("\nТоп-3 клієнти за сумою покупок:")
for row in cur.fetchall():
    print("  ", row)

# ---------- UPDATE ----------
cur.execute("UPDATE books SET price = ROUND(price * 0.9, 2) WHERE year < %s", (1980,))
print("\nUPDATE: знижка 10% на книги до 1980 року, оновлено рядків:", cur.rowcount)

cur.execute("""
    UPDATE orders SET status = 'completed'
    WHERE status IN ('new', 'shipped')
      AND order_date < CURRENT_DATE - INTERVAL '30 days'
""")
print("UPDATE: старі замовлення позначено виконаними, рядків:", cur.rowcount)

# ---------- DELETE ----------
cur.execute("DELETE FROM orders WHERE status = %s", ("cancelled",))
print("DELETE: видалено скасованих замовлень:", cur.rowcount)

conn.commit()
cur.close()
conn.close()