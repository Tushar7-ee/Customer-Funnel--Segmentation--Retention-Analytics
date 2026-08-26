"""
run_sql_kpis.py
---------------
Loads transactions.csv into a local SQLite database and executes each SQL
script in /sql, saving results into /outputs as CSVs. This proves the SQL
layer runs end-to-end against real data (not just written, but executed).
"""

import sqlite3
import pandas as pd
from pathlib import Path

BASE = Path("/home/claude/customer-analytics")
conn = sqlite3.connect(":memory:")

df = pd.read_csv(BASE / "data" / "transactions.csv")
df.to_sql("transactions", conn, index=False, if_exists="replace")

sql_files = [
    "01_acquisition_kpis.sql",
    "02_engagement_kpis.sql",
    "03_cohort_retention.sql",
    "04_rfm_base.sql",
]

for fname in sql_files:
    query = (BASE / "sql" / fname).read_text()
    result = pd.read_sql_query(query, conn)
    out_name = fname.replace(".sql", ".csv")
    result.to_csv(BASE / "outputs" / out_name, index=False)
    print(f"{fname:30s} -> {len(result):5d} rows -> outputs/{out_name}")

conn.close()
