"""
rfm_segmentation.py
--------------------
Takes the raw Recency/Frequency/Monetary values produced by the SQL layer
(outputs/04_rfm_base.csv) and scores each customer 1-5 on each dimension
using quintiles, then maps the combined score to a business-readable segment
(Champions, Loyal, At Risk, Hibernating, etc.)
"""

import pandas as pd
from pathlib import Path

BASE = Path("/home/claude/customer-analytics")
rfm = pd.read_csv(BASE / "outputs" / "04_rfm_base.csv")

# Quintile scoring: recency is inverted (lower days-since-last-order = better)
rfm["R_score"] = pd.qcut(rfm["recency_days"], 5, labels=[5, 4, 3, 2, 1]).astype(int)
rfm["F_score"] = pd.qcut(rfm["frequency"].rank(method="first"), 5, labels=[1, 2, 3, 4, 5]).astype(int)
rfm["M_score"] = pd.qcut(rfm["monetary"], 5, labels=[1, 2, 3, 4, 5]).astype(int)
rfm["RFM_score"] = rfm["R_score"].astype(str) + rfm["F_score"].astype(str) + rfm["M_score"].astype(str)
rfm["RFM_total"] = rfm[["R_score", "F_score", "M_score"]].sum(axis=1)


def segment(row):
    r, f, m = row["R_score"], row["F_score"], row["M_score"]
    if r >= 4 and f >= 4 and m >= 4:
        return "Champions"
    if r >= 3 and f >= 3:
        return "Loyal Customers"
    if r >= 4 and f <= 2:
        return "Recent / New Customers"
    if r <= 2 and f >= 4:
        return "At Risk (High Value)"
    if r <= 2 and f <= 2 and m <= 2:
        return "Hibernating / Lost"
    if r == 3 and f <= 3:
        return "Needs Attention"
    return "Potential Loyalist"


rfm["segment"] = rfm.apply(segment, axis=1)

rfm.to_csv(BASE / "outputs" / "rfm_segmented.csv", index=False)

summary = (
    rfm.groupby("segment")
    .agg(customers=("customer_id", "count"),
         avg_recency_days=("recency_days", "mean"),
         avg_frequency=("frequency", "mean"),
         avg_monetary=("monetary", "mean"),
         total_revenue=("monetary", "sum"))
    .sort_values("total_revenue", ascending=False)
    .round(1)
)
summary["pct_of_customers"] = (summary["customers"] / summary["customers"].sum() * 100).round(1)
summary["pct_of_revenue"] = (summary["total_revenue"] / summary["total_revenue"].sum() * 100).round(1)
summary.to_csv(BASE / "outputs" / "rfm_segment_summary.csv")

print(summary)
