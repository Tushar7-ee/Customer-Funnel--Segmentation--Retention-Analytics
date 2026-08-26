# Customer Funnel, Segmentation & Retention Analytics

End-to-end analysis of e-commerce customer transaction data to measure
**acquisition, engagement, and retention KPIs**, segment customers using
**RFM (Recency, Frequency, Monetary) analysis**, and **forecast** near-term
revenue — the kind of analysis a growth/lifecycle/CRM analytics team runs
monthly to decide where to spend retention and acquisition budget.

> Note: this repo uses a synthetically generated but realistically-modeled
> transaction dataset (customer-level purchase behavior with built-in churn
> and loyalty patterns) so the full pipeline is runnable and reproducible
> end-to-end without a proprietary data source.

## Key Technologies
SQL (SQLite) · Python (Pandas, NumPy) · Excel (openpyxl, formula-driven) ·
RFM Analysis · Cohort Analysis · Time-series Forecasting

## What this project does

1. **Acquisition KPIs (SQL)** — new customers per month (cohort inflow).
2. **Engagement KPIs (SQL)** — monthly active customers, orders per active
   customer, and Average Order Value (AOV) trend.
3. **Retention / Cohort Analysis (SQL + Python)** — a month-by-month cohort
   retention matrix, pivoted into the classic "cohort triangle," plus an
   averaged retention curve across all cohorts.
4. **RFM Segmentation (Python)** — quintile-scores every customer on
   Recency, Frequency, and Monetary value, then maps combined scores into
   7 business-readable segments (Champions, Loyal Customers, At Risk,
   Hibernating, etc.).
5. **Forecasting (Python)** — projects next-quarter monthly revenue using
   a transparent linear-trend + weighted-moving-average blend (chosen over
   a black-box library so the method is fully explainable in an interview).
6. **Excel Deliverable** — a formula-driven (`COUNTIF`/`SUMIF`/`AVERAGEIF`)
   workbook summarizing the segmentation, suitable for a non-technical
   stakeholder to open directly.

## Repository Structure

```
customer-analytics/
├── data/
│   └── transactions.csv                 # synthetic transaction-level data (23,951 rows / 3,224 customers)
├── sql/
│   ├── 01_acquisition_kpis.sql          # new customers by month
│   ├── 02_engagement_kpis.sql           # MAC, orders/customer, AOV
│   ├── 03_cohort_retention.sql          # cohort retention matrix (long format)
│   └── 04_rfm_base.sql                  # raw recency/frequency/monetary per customer
├── python/
│   ├── generate_data.py                 # synthetic data generator (loyalty-driven churn model)
│   ├── run_sql_kpis.py                  # loads CSV into SQLite, executes all .sql files
│   ├── rfm_segmentation.py              # quintile scoring + segment mapping
│   ├── cohort_analysis.py               # pivots cohort data into matrix + avg retention curve
│   ├── forecasting.py                   # trend + weighted moving average forecast
│   └── build_excel_summary.py           # formula-driven Excel workbook builder
└── outputs/
    ├── 01_acquisition_kpis.csv, 02_engagement_kpis.csv, 03_cohort_retention.csv, 04_rfm_base.csv
    ├── rfm_segmented.csv, rfm_segment_summary.csv
    ├── cohort_retention_matrix.csv, avg_retention_curve.csv
    ├── revenue_trend_fit.csv, revenue_forecast_next_quarter.csv
    ├── retention_curve.png, revenue_forecast.png, segment_revenue.png
    └── Customer_RFM_Segmentation.xlsx
```

## How to run it end-to-end

```bash
pip install pandas numpy openpyxl matplotlib

python python/generate_data.py          # builds data/transactions.csv
python python/run_sql_kpis.py           # runs all SQL against SQLite, saves outputs/
python python/rfm_segmentation.py       # RFM scoring + segments
python python/cohort_analysis.py        # cohort matrix + retention curve
python python/forecasting.py            # next-quarter revenue forecast
python python/build_excel_summary.py    # Excel deliverable
```

## Key Findings (from this run)

**RFM Segmentation — revenue is highly concentrated:**

| Segment | % of Customers | % of Revenue | Avg Recency (days) | Avg Frequency |
|---|---|---|---|---|
| Champions | 17.7% | **51.2%** | 49 | 19.3 |
| Loyal Customers | 23.9% | 23.3% | 178 | 8.3 |
| At Risk (High Value) | 9.2% | 16.4% | 461 | 11.1 |
| Potential Loyalist | 13.9% | 4.8% | 517 | 3.4 |
| Recent / New Customers | 12.0% | 2.1% | 40 | 1.6 |
| Hibernating / Lost | 16.9% | 1.3% | 538 | 1.4 |
| Needs Attention | 6.3% | 0.9% | 265 | 1.7 |

- The top ~18% of customers (**Champions**) generate **over half of total
  revenue** — the classic Pareto pattern that justifies prioritizing
  loyalty/VIP programs over broad-based discounting.
- **At Risk (High Value)** customers (9.2% of the base) have high historical
  frequency but haven't purchased in ~15 months on average — this is the
  single highest-leverage win-back segment (16.4% of historical revenue is
  tied up here).
- **Hibernating/Lost** customers make up 16.9% of the base but only 1.3% of
  revenue — low-cost/low-priority for win-back campaigns.

**Retention / Cohort Analysis:**
- Retention shows a steep month-1 cliff (**100% → 49.8%**) then stabilizes
  into a longer tail, dropping to roughly **21% by month 8** — meaning the
  first 30-60 days after acquisition are the highest-leverage window for
  onboarding/retention interventions.

**Forecasting:**
- Monthly revenue trend is growing at roughly **+$1,762/month**.
- Blended trend + momentum model projects monthly revenue of **~$159K,
  ~$160K, ~$161K** over the next quarter.

## How to talk about this in an interview

- **SQL**: Explain the acquisition/engagement/retention KPI queries — window-
  free cohort-offset math using date arithmetic, `GROUP BY` rollups, and why
  cohort analysis needs a self-referencing "first purchase" CTE.
- **RFM**: Explain quintile binning (`pd.qcut`), why recency is inverted
  (lower days = better = higher score), and how the 3 scores combine into
  actionable segments a marketing team can target differently.
- **Cohort Analysis**: Explain the pivot from long format (cohort_month,
  month_offset, retention_pct) to a matrix, and what the retention curve
  shape tells you about product/onboarding health.
- **Forecasting**: Explain the trade-off of picking an interpretable
  trend + moving-average blend over a more complex model (ARIMA/Prophet)
  for a first-pass, stakeholder-facing forecast — and how you'd validate it
  (holdout months, MAPE) if this were production.
- **Business impact**: Tie segments to action — Champions get loyalty/VIP
  treatment, At-Risk-High-Value get targeted win-back campaigns, Hibernating
  get low-cost automated nudges (not premium spend).
