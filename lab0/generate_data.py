import random
import psycopg2
from faker import Faker
from config import DB_CONFIG
from pathlib import Path

fake = Faker()
conn = psycopg2.connect(**DB_CONFIG)
cur = conn.cursor()

with open(Path(__file__).parent / "schema.sql", encoding="utf-8") as f:
    cur.execute(f.read())

for _ in range(20):
    cur.execute("INSERT INTO authors (name, country) VALUES (%s, %s)",
                (fake.name(), fake.country()))

for _ in range(100):
    cur.execute(
        "INSERT INTO books (title, year, price, author_id) VALUES (%s, %s, %s, %s)",
        (fake.sentence(nb_words=3).rstrip("."),
         random.randint(1950, 2024),
         round(random.uniform(100, 900), 2),
         random.randint(1, 20)))

conn.commit()
cur.close()
conn.close()
print("Дані згенеровано")