import statistics
import sys
import time
from pathlib import Path

import psycopg2

HERE = Path(__file__).parent
sys.path.append(str(HERE.parent / "lab0"))  
from config import DB_CONFIG  
from analytics_queries import QUERIES  

REPEATS = 5  
MODELS = ["oltp", "star", "snowflake"]

conn = psycopg2.connect(**DB_CONFIG)
conn.set_client_encoding("UTF8")
conn.autocommit = True
cur = conn.cursor()


def run_sql_file(name: str) -> float:
    t0 = time.perf_counter()
    cur.execute((HERE / name).read_text(encoding="utf-8"))
    return time.perf_counter() - t0


# ---------- 1. Побудова схем і ETL ----------
print("=== ETL ===")
etl = {}
for model in ["star", "snowflake"]:
    t_schema = run_sql_file(f"schema_{model}.sql")
    t_load = run_sql_file(f"load_{model}.sql")
    cur.execute("ANALYZE")  # свіжа статистика для планувальника
    etl[model] = t_schema + t_load
    print(f"{model:10s} створення схеми + завантаження: {etl[model]:.2f} с")

# ---------- 2. Кількість рядків і розмір ----------
print("\n=== Таблиці ===")
for schema in ["star", "snowflake"]:
    cur.execute("""
        SELECT c.relname, c.reltuples::BIGINT
        FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace
        WHERE n.nspname = %s AND c.relkind = 'r' ORDER BY c.relname""", (schema,))
    rows = cur.fetchall()
    cur.execute("""
        SELECT SUM(pg_total_relation_size(c.oid)) / 1024.0 / 1024
        FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace
        WHERE n.nspname = %s AND c.relkind = 'r'""", (schema,))
    size_mb = cur.fetchone()[0]
    print(f"\nСхема {schema}: {len(rows)} таблиць, {size_mb:.1f} МБ (з індексами)")
    for name, n in rows:
        print(f"  {name:15s} {n:>10,}")

# ---------- 3. Запити ----------
cur.execute("SELECT country FROM public.customers GROUP BY country ORDER BY COUNT(*) DESC, country LIMIT 1")
top_country = cur.fetchone()[0]
params = {"country": top_country}


def run(sql):
    cur.execute(sql, params)
    return cur.fetchall()


results = []
print("\n=== Порівняння продуктивності (медіана, мс) ===")
for qname, variants in QUERIES.items():
    row = {"query": qname}
    totals = {}
    for model in MODELS:
        sql = variants[model]
        data = run(sql)  # прогрів кешу
        times = []
        for _ in range(REPEATS):
            t0 = time.perf_counter()
            run(sql)
            times.append((time.perf_counter() - t0) * 1000)
        row[model] = statistics.median(times)
        totals[model] = (len(data), round(float(sum(r[-1] for r in data)), 2))
    row["joins_star"] = variants["star"].upper().count(" JOIN ")
    row["joins_snowflake"] = variants["snowflake"].upper().count(" JOIN ")
    ok = totals["oltp"] == totals["star"] == totals["snowflake"]
    row["results_match"] = ok
    results.append(row)
    print(f"\n{qname}")
    print(f"  oltp {row['oltp']:8.1f} | star {row['star']:8.1f} | snowflake {row['snowflake']:8.1f}"
          f"   (JOIN: зірка {row['joins_star']}, сніжинка {row['joins_snowflake']})"
          f"   результати збігаються: {'так' if ok else 'НІ ' + str(totals)}")

# ---------- 4. Збереження для звіту ----------
import csv  # noqa: E402

with open(HERE / "results.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(results[0].keys()))
    w.writeheader()
    for r in results:
        w.writerow({k: (round(v, 2) if isinstance(v, float) else v) for k, v in r.items()})
print("\nРезультати збережено в lab2/results.csv")

cur.close()
conn.close()
