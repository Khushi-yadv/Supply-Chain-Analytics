# Supply Chain Delivery Risk & Performance Analytics

End-to-end analytics project on 180K+ orders from the DataCo Smart Supply Chain
dataset — built to identify supply chain performance bottlenecks, predict
late-delivery risk before shipment, and automate flagging of high-risk orders.

## Problem
54.8% of all orders in the dataset were delivered late. The goal: find *why*,
predict risk *before* shipment, and prototype an automated alert system that
supply chain planners could act on.

## Approach
1. **Data preparation** (Python/pandas) — cleaned 180,519 orders, removed PII,
   engineered shipping-delay and time-based features.
2. **SQL analysis** (`sql/analysis_queries.sql`) — CTEs, window functions, ABC
   (Pareto) analysis, and cohort breakdowns to find performance bottlenecks
   by region, shipping mode, and customer segment.
3. **Predictive model** (`python/late_delivery_risk_model.py`) — Random Forest
   classifier trained only on pre-shipment-known features (no data leakage)
   to flag high-risk orders at order time. ROC-AUC 0.74.
4. **Automation prototype** (`python/automated_risk_alerts.py`) — simulates a
   daily scheduled job that scores incoming orders and writes a high-risk
   alert file for the ops/planning team.
5. **Power BI dashboard** — regional performance, shipping-mode SLA analysis,
   and monthly demand trends (source tables in `powerbi_source/`).

## Key findings
- **Shipping mode, not distance or region, is the dominant driver of late
  delivery** — First Class orders were late 95% of the time vs. 38% for
  Standard Class, pointing to a broken SLA-setting process rather than a
  logistics capacity problem.
- Central/East Africa and South Asia had the highest late-delivery rates
  among regions (~56-58%).
- A small set of products (ABC "A" class) drove the majority of profit —
  useful for prioritizing inventory/service-level investment.

## Repo structure
```
data/              cleaned dataset
sql/               SQL analysis queries (DuckDB/MySQL-compatible)
python/            risk prediction model + automation script
powerbi_source/    fact & summary tables feeding the Power BI dashboard
```

## Tools
Python (pandas, scikit-learn), SQL (DuckDB), Power BI, Excel

## Dataset
[DataCo Smart Supply Chain for Big Data Analysis](https://www.kaggle.com/datasets/shashwatwork/dataco-smart-supply-chain-for-big-data-analysis) (Kaggle)
