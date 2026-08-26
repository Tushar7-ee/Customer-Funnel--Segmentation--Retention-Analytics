"""
forecasting.py
---------------
Forecasts next-quarter monthly revenue using a simple, explainable approach
suited for a portfolio/interview context:
  1. Fit a linear trend on monthly revenue (least squares).
  2. Compute a 3-month weighted moving average to smooth noise.
  3. Blend trend + moving average momentum to project the next 3 months.

This intentionally avoids "black box" libraries (e.g. Prophet) so every step
can be explained in an interview: trend component, seasonality/momentum
component, and the final blended forecast.
"""

import numpy as np
import pandas as pd
from pathlib import Path

BASE = Path("/home/claude/customer-analytics")
eng = pd.read_csv(BASE / "outputs" / "02_engagement_kpis.csv")
eng["month"] = pd.to_datetime(eng["month"])
eng = eng.sort_values("month").reset_index(drop=True)

y = eng["monthly_revenue"].values
x = np.arange(len(y))

# 1. Linear trend (least squares fit)
slope, intercept = np.polyfit(x, y, 1)
trend = slope * x + intercept

# 2. 3-month weighted moving average (more weight on recent months)
weights = np.array([1, 2, 3])
wma = eng["monthly_revenue"].rolling(3).apply(lambda v: np.dot(v, weights) / weights.sum(), raw=True)

# 3. Blend: 60% trend-projection, 40% last WMA momentum, for next 3 months
last_wma = wma.iloc[-1]
forecast_months = 3
future_x = np.arange(len(y), len(y) + forecast_months)
trend_forecast = slope * future_x + intercept
blended_forecast = 0.6 * trend_forecast + 0.4 * last_wma

future_dates = pd.date_range(eng["month"].iloc[-1] + pd.DateOffset(months=1), periods=forecast_months, freq="MS")
forecast_df = pd.DataFrame({
    "month": future_dates,
    "forecast_revenue": np.round(blended_forecast, 2)
})

eng["trend"] = np.round(trend, 2)
eng["wma_3mo"] = wma.round(2)
eng.to_csv(BASE / "outputs" / "revenue_trend_fit.csv", index=False)
forecast_df.to_csv(BASE / "outputs" / "revenue_forecast_next_quarter.csv", index=False)

print(f"Monthly trend slope: ${slope:,.0f} revenue change per month")
print("\nNext-quarter forecast:")
print(forecast_df.to_string(index=False))
