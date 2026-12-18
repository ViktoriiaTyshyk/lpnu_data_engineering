import sys
from pathlib import Path

import numpy as np
import pandas as pd

N_ROWS = int(sys.argv[1]) if len(sys.argv) > 1 else 1_000_000
OUT = Path(__file__).parent / "data" / "transactions.csv"
OUT.parent.mkdir(exist_ok=True)

rng = np.random.default_rng(42)

categories = ["Groceries", "Restaurants", "Transport", "Electronics", "Clothing",
              "Health", "Travel", "Entertainment", "Utilities", "Education"]
countries = ["US", "DE", "UA", "PL", "FR", "GB", "ES", "IT", "CA", "NL"]
currencies = ["USD", "EUR", "UAH", "PLN", "GBP"]
methods = ["card", "cash", "transfer", "mobile"]
statuses = ["completed", "pending", "failed", "refunded"]

start = np.datetime64("2023-01-01T00:00:00")
seconds_in_2_years = 2 * 365 * 24 * 3600

df = pd.DataFrame({
    "transaction_id": np.arange(1, N_ROWS + 1),
    "timestamp": start + rng.integers(0, seconds_in_2_years, N_ROWS).astype("timedelta64[s]"),
    "customer_id": rng.integers(1, 100_001, N_ROWS),
    "merchant_category": rng.choice(categories, N_ROWS),
    "country": rng.choice(countries, N_ROWS),
    "currency": rng.choice(currencies, N_ROWS),
    "payment_method": rng.choice(methods, N_ROWS, p=[0.6, 0.1, 0.2, 0.1]),
    "status": rng.choice(statuses, N_ROWS, p=[0.85, 0.07, 0.05, 0.03]),
    "amount": np.round(rng.lognormal(mean=3.5, sigma=1.0, size=N_ROWS), 2),
    "is_fraud": rng.random(N_ROWS) < 0.005,
})

df.to_csv(OUT, index=False)
print(f"Збережено {N_ROWS:,} рядків -> {OUT} ({OUT.stat().st_size / 1024 ** 2:.1f} МБ)")
