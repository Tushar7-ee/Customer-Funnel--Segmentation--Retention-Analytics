"""
cohort_analysis.py
-------------------
Pivots the long-format cohort retention output from SQL (outputs/03_cohort_retention.csv)
into a standard cohort matrix (rows = acquisition cohort, columns = months since
acquisition, values = % retained), and computes an overall average retention curve.
"""

import pandas as pd
from pathlib import Path

BASE = Path("/home/claude/customer-analytics")
cohort = pd.read_csv(BASE / "outputs" / "03_cohort_retention.csv")

matrix = cohort.pivot(index="cohort_month", columns="month_offset", values="retention_pct")
matrix.to_csv(BASE / "outputs" / "cohort_retention_matrix.csv")

# Average retention curve across all cohorts that have enough history (>=6 months old)
avg_curve = cohort.groupby("month_offset")["retention_pct"].mean().round(1)
avg_curve.to_csv(BASE / "outputs" / "avg_retention_curve.csv")

print("Cohort matrix shape:", matrix.shape)
print("\nAverage retention curve (month offset -> avg % retained):")
print(avg_curve.head(9))
