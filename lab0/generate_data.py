import random
from pathlib import Path

import psycopg2
from faker import Faker
from psycopg2.extras import execute_values

from config import DB_CONFIG

N_AUTHORS = 30
N_BOOKS = 200
N_CUSTOMERS = 500
N_ORDERS = 100000

CATEGORIES = ["Fiction", "Mystery", "History", "Science", "Romance",
              "Fantasy", "Biography", "Programming"]
STATUSES = ["completed", "shipped", "new", "cancelled"]
STATUS_WEIGHTS = [60, 20, 10, 10]

fake = Faker()

conn = psycopg2.connect(**DB_CONFIG)
cur = conn.cursor()

# 1. Створення таблиць (з DROP на початку)
with open(Path(__file__).parent / "schema.sql", encoding="utf-8") as f:
    cur.execute(f.read())

# 2. Довідники
execute_values(cur, "INSERT INTO authors (name, country) VALUES %s",
               [(fake.name(), fake.country()) for _ in range(N_AUTHORS)])

execute_values(cur, "INSERT INTO categories (name) VALUES %s",
               [(c,) for c in CATEGORIES])

books = []
for _ in range(N_BOOKS):
    books.append((
        fake.sentence(nb_words=3).rstrip("."),
        random.randint(1950, 2024),
        round(random.uniform(100, 900), 2),
        random.randint(1, N_AUTHORS),
        random.randint(1, len(CATEGORIES)),
    ))
execute_values(cur, "INSERT INTO books (title, year, price, author_id, category_id) VALUES %s",
               books)

execute_values(cur, "INSERT INTO customers (name, email, city, country) VALUES %s",
               [(fake.name(), fake.email(), fake.city(), fake.country())
                for _ in range(N_CUSTOMERS)])

# 3. Замовлення
orders = []
for _ in range(N_ORDERS):
    orders.append((
        random.randint(1, N_CUSTOMERS),
        fake.date_between(start_date="-2y", end_date="today"),
        random.choices(STATUSES, weights=STATUS_WEIGHTS)[0],
    ))
execute_values(cur, "INSERT INTO orders (customer_id, order_date, status) VALUES %s",
               orders)

# 4. Позиції замовлень (id замовлень 1..N_ORDERS, бо таблиці створені заново)
items = []
for order_id in range(1, N_ORDERS + 1):
    for book_id in random.sample(range(1, N_BOOKS + 1), random.randint(1, 5)):
        unit_price = books[book_id - 1][2]  # ціна книги на момент замовлення
        items.append((order_id, book_id, random.randint(1, 3), unit_price))
execute_values(cur, "INSERT INTO order_items (order_id, book_id, quantity, unit_price) VALUES %s",
               items)

conn.commit()
cur.close()
conn.close()
print(f"Дані згенеровано: {N_AUTHORS} авторів, {N_BOOKS} книг, "
      f"{N_CUSTOMERS} клієнтів, {N_ORDERS} замовлень, {len(items)} позицій")