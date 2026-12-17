import psycopg2
from config import DB_CONFIG

conn = psycopg2.connect(**DB_CONFIG)
cur = conn.cursor()

# SELECT: книги з іменами авторів, дорожчі за 500
cur.execute("""
    SELECT b.title, a.name, b.price
    FROM books b JOIN authors a ON a.author_id = b.author_id
    WHERE b.price > %s ORDER BY b.price DESC LIMIT 5
""", (500,))
print("Топ-5 дорогих книг:")
for row in cur.fetchall():
    print(row)

# SELECT з агрегацією
cur.execute("""
    SELECT a.name, COUNT(*) FROM books b
    JOIN authors a USING (author_id)
    GROUP BY a.name ORDER BY 2 DESC LIMIT 3
""")
print("Автори з найбільшою кількістю книг:", cur.fetchall())

# UPDATE: знижка 10% на старі книги
cur.execute("UPDATE books SET price = price * 0.9 WHERE year < 1980")
print("Оновлено рядків:", cur.rowcount)

# DELETE: видалити книги дешевше 150
cur.execute("DELETE FROM books WHERE price < %s", (150,))
print("Видалено рядків:", cur.rowcount)

conn.commit()
cur.close()
conn.close()