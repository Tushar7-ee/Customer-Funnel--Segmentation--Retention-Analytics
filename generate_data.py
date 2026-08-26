"""
generate_data.py
----------------
Creates a realistic synthetic e-commerce transactions dataset so the whole
pipeline (SQL KPIs -> RFM segmentation -> cohort analysis -> forecasting)
can be run end-to-end and produce real numbers for a portfolio project.

Output: data/transactions.csv
Columns: customer_id, order_id, order_date, category, quantity, unit_price, revenue
"""

import numpy as np
import pandas as pd
from datetime import datetime, timedelta

np.random.seed(42)

N_CUSTOMERS = 4000
START_DATE = datetime(2023, 1, 1)
END_DATE = datetime(2024, 12, 31)
CATEGORIES = ["Electronics", "Apparel", "Home & Kitchen", "Beauty", "Sports", "Books"]

# Assign each customer an acquisition month (cohort) and a "loyalty" score that
# drives both purchase frequency and probability of churn -> creates realistic
# retention curves and RFM spread instead of pure random noise.
total_days = (END_DATE - START_DATE).days
acquisition_offsets = np.random.exponential(scale=total_days / 2.2, size=N_CUSTOMERS).astype(int)
acquisition_offsets = np.clip(acquisition_offsets, 0, total_days - 30)
acquisition_dates = [START_DATE + timedelta(days=int(d)) for d in acquisition_offsets]

loyalty = np.random.beta(a=2, b=5, size=N_CUSTOMERS)  # skewed: most customers low-moderate loyalty
segment_bias = np.random.choice(["low", "mid", "high"], size=N_CUSTOMERS, p=[0.55, 0.30, 0.15])
avg_order_value_base = {"low": 25, "mid": 55, "high": 120}
purchase_rate_base = {"low": 0.5, "mid": 1.3, "high": 2.6}  # orders per month while active

rows = []
order_id = 100000

for i in range(N_CUSTOMERS):
    cust_id = f"CUST-{i+1:05d}"
    acq_date = acquisition_dates[i]
    seg = segment_bias[i]
    l = loyalty[i]

    # Active lifespan in months: loyal customers churn later
    lifespan_months = max(1, int(np.random.exponential(scale=4 + l * 20)))
    monthly_rate = purchase_rate_base[seg] * (0.6 + l)

    current = acq_date
    month_count = 0
    while month_count < lifespan_months and current <= END_DATE:
        n_orders_this_month = np.random.poisson(lam=max(monthly_rate, 0.05))
        for _ in range(n_orders_this_month):
            order_day_offset = np.random.randint(0, 28)
            order_date = current + timedelta(days=order_day_offset)
            if order_date > END_DATE:
                continue
            category = np.random.choice(CATEGORIES)
            qty = np.random.randint(1, 4)
            aov = avg_order_value_base[seg]
            unit_price = round(np.random.gamma(shape=4, scale=aov / 4), 2)
            revenue = round(unit_price * qty, 2)
            rows.append([cust_id, order_id, order_date.strftime("%Y-%m-%d"),
                         category, qty, unit_price, revenue])
            order_id += 1
        current += timedelta(days=30)
        month_count += 1

df = pd.DataFrame(rows, columns=["customer_id", "order_id", "order_date",
                                  "category", "quantity", "unit_price", "revenue"])
df = df.sort_values(["order_date", "customer_id"]).reset_index(drop=True)
df.to_csv("/home/claude/customer-analytics/data/transactions.csv", index=False)

print(f"Generated {len(df):,} transactions for {df['customer_id'].nunique():,} customers")
print(f"Date range: {df['order_date'].min()} to {df['order_date'].max()}")
print(f"Total revenue: ${df['revenue'].sum():,.2f}")
