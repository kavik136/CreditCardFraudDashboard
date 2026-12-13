# Project Synopsis — Credit Card Transaction and Fraud Pattern Analysis

## Problem

Payment teams need a concise view of transaction activity and suspicious patterns across customers, merchants, channels, and time. Fraud is uncommon relative to legitimate activity, so aggregate spend alone can conceal shifts in fraud rate, amount, timing, or authorization outcomes. This project creates a reproducible synthetic card portfolio and an interactive dashboard for examining those patterns.

## Objectives

1. Generate a deterministic portfolio with at least 25,000 transactions, four linked entity tables, and a documented fraud label.
2. Detect and record every deliberately injected source-data defect; produce cleaned, relationally consistent CSVs.
3. Calculate at least eight transaction and fraud KPIs and answer seven business questions using SQLite.
4. Deliver an interactive dashboard with cross-page filters, at least four headline KPIs, multiple analytical views, and a transaction explorer.

## Business questions

- How do fraud counts, amounts, and rates move over time?
- Which channels, merchant categories, and regions show the highest fraud rates?
- When do fraudulent transactions cluster by hour and weekday?
- What do transaction amounts look like for fraud compared with legitimate activity?
- How much approved fraud exposure is present in the selected period?
- Which synthetic fraud typologies and merchants contribute most to flagged activity?
- How do authorization outcomes differ between fraudulent and legitimate transactions?

## Scope

**Included:** deterministic INR card data for an India-focused portfolio; source-quality defects; pandas cleaning; SQLite star schema and queries; KPI/chart exports; Streamlit dashboard; documentation and integrity checks.

**Excluded:** real personal/card data, a predictive ML model, live payment feeds, production fraud decisions, and claims about real fraud prevalence.

## Tools and deliverables

Python, pandas, NumPy, SQLite, SQL, Plotly, Streamlit, Jupyter, and pytest. Deliverables include raw and cleaned data, generator, cleaner, SQLite schema and query exports, dashboard, notebook, QA records, README, and final report.

## Six-week plan

| Week | Work |
|---|---|
| 1 | Define scope, schema, and synthetic-data assumptions |
| 2 | Generate data and document its fields |
| 3 | Clean data and build the SQLite model |
| 4 | Implement SQL questions, KPI analysis, and charts |
| 5 | Build dashboard and notebook |
| 6 | Check data integrity, refine documentation, and prepare the demo |

## Expected outcome

A self-contained teaching project where a reviewer can regenerate the dataset, trace injected defects through cleaning, inspect SQL and KPI outputs, and explore fraud patterns in a polished dashboard. All figures are illustrative synthetic results.
