import statistics
import time
from pathlib import Path

import pandas as pd
import pyarrow.csv as pacsv
import pyarrow.parquet as pq

DATA_DIR = Path(__file__).parent / "data"
CSV_PATH = DATA_DIR / "transactions.csv"
CODECS = ["none", "snappy", "gzip", "zstd"]
REPEATS = 3  


def timed(func):
    """Повертає медіана часу в секундах, результат останнього запуску."""
    times, result = [], None
    for _ in range(REPEATS):
        t0 = time.perf_counter()
        result = func()
        times.append(time.perf_counter() - t0)
    return statistics.median(times), result


def mb(path: Path) -> float:
    return path.stat().st_size / 1024 ** 2


# Конвертація 
print(f"Читаю {CSV_PATH.name} ({mb(CSV_PATH):.1f} МБ)...")
table = pacsv.read_csv(CSV_PATH)
print(f"Рядків: {table.num_rows:,}, стовпців: {table.num_columns}\n")

parquet_files = {}
size_rows = [{"format": "CSV", "size_mb": mb(CSV_PATH), "write_s": None}]

for codec in CODECS:
    path = DATA_DIR / f"transactions_{codec}.parquet"
    t0 = time.perf_counter()
    pq.write_table(table, path, compression=codec)
    write_s = time.perf_counter() - t0
    parquet_files[codec] = path
    size_rows.append({"format": f"Parquet ({codec})", "size_mb": mb(path), "write_s": write_s})

sizes = pd.DataFrame(size_rows)
sizes["ratio_vs_csv"] = sizes["size_mb"].iloc[0] / sizes["size_mb"]
print("=== Розмір файлів ===")
print(sizes.round(2).to_string(index=False))

# Запити 
# Кожен запит записаний двічі: для CSV і для Parquet.


def q1_csv():  # сума по одному стовпцю
    return pd.read_csv(CSV_PATH, usecols=["amount"])["amount"].sum()


def q1_parquet(path):
    return pd.read_parquet(path, columns=["amount"])["amount"].sum()


def q2_csv():  # середній чек по категоріях (2 стовпці + групування)
    df = pd.read_csv(CSV_PATH, usecols=["merchant_category", "amount"])
    return df.groupby("merchant_category")["amount"].mean()


def q2_parquet(path):
    df = pd.read_parquet(path, columns=["merchant_category", "amount"])
    return df.groupby("merchant_category")["amount"].mean()


def q3_csv():  # фільтр + групування: сума успішних карткових платежів по країнах
    df = pd.read_csv(CSV_PATH, usecols=["country", "amount", "status", "payment_method"])
    df = df[(df["status"] == "completed") & (df["payment_method"] == "card")]
    return df.groupby("country")["amount"].sum()


def q3_parquet(path):
    df = pd.read_parquet(
        path,
        columns=["country", "amount", "status", "payment_method"],
        filters=[("status", "==", "completed"), ("payment_method", "==", "card")],
    )
    return df.groupby("country")["amount"].sum()


def q4_csv():  # читання всіх стовпців
    return len(pd.read_csv(CSV_PATH))


def q4_parquet(path):
    return len(pd.read_parquet(path))


queries = {
    "Q1: SUM(amount)": (q1_csv, q1_parquet),
    "Q2: AVG(amount) GROUP BY category": (q2_csv, q2_parquet),
    "Q3: фільтр + SUM GROUP BY country": (q3_csv, q3_parquet),
    "Q4: читання всіх стовпців": (q4_csv, q4_parquet),
}

# Для порівняння запитів беремо Parquet зі snappy 
QUERY_CODEC = "snappy"

rows = []
for name, (f_csv, f_parquet) in queries.items():
    t_csv, _ = timed(f_csv)
    t_pq, _ = timed(lambda: f_parquet(parquet_files[QUERY_CODEC]))
    rows.append({"query": name, "csv_s": t_csv, "parquet_s": t_pq, "speedup": t_csv / t_pq})

results = pd.DataFrame(rows)
print(f"\n=== Час запитів (медіана з {REPEATS} запусків, Parquet: {QUERY_CODEC}) ===")
print(results.round(3).to_string(index=False))

# Вплив кодека на швидкість читання 
codec_rows = []
for codec, path in parquet_files.items():
    t, _ = timed(lambda: q2_parquet(path))
    codec_rows.append({"codec": codec, "size_mb": mb(path), "q2_s": t})
print("\n=== Кодеки: розмір і час запиту Q2 ===")
print(pd.DataFrame(codec_rows).round(3).to_string(index=False))

# Метадані Parquet
meta = pq.ParquetFile(parquet_files[QUERY_CODEC]).metadata
print(f"\nParquet: row groups = {meta.num_row_groups}, рядків = {meta.num_rows:,}")
print("Схема:")
print(pq.ParquetFile(parquet_files[QUERY_CODEC]).schema_arrow)

# Збереження результатів у файли для звіту 
sizes.round(3).to_csv(DATA_DIR / "result_sizes.csv", index=False)
results.round(4).to_csv(DATA_DIR / "result_queries.csv", index=False)
print("\nРезультати збережено в data/result_sizes.csv та data/result_queries.csv")
