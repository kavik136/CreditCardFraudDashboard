# Final Project Report — Aegis Fraud Intelligence

## Abstract

Aegis is an end-to-end analytics dashboard for a reproducibly generated credit-card transaction portfolio. The project demonstrates data generation, data-quality issue handling, relational modeling, SQL analysis, KPI reporting, and interactive visualization. All observations are synthetic and are not estimates of real payment fraud.

## Problem and objectives

Transaction volume and total spend alone do not reveal changes in fraudulent activity. This project creates linked card, cardholder, merchant, and transaction records; traces deliberate data-quality defects through a pandas cleaning pipeline; answers seven business questions in SQLite; and displays the resulting patterns in Streamlit.

## Data and cleaning

The generator uses a fixed seed (`20261212`) to create 3,600 cardholders, 4,200 cards, 560 merchants, and 30,000 base transactions in 2025. The portfolio is India-focused and uses INR amounts, Indian state/region groupings, token-like identifiers, merchant categories, multiple payment channels, UTC timestamps, and a probabilistic fraud label. No PAN, real names, or external records are used.

| Quality issue | Raw defect count | Cleaning treatment |
|---|---:|---|
| Exact duplicate transaction rows | 45 | Keep the first transaction ID; log the removed source row |
| Missing transaction amount | 12 | Exclude because transaction value is required |
| Non-positive transaction amount | 12 | Exclude invalid amount and log the row |
| Missing channel / authorization | 12 each | Replace with explicit `unknown` category |
| Inconsistent channel / authorization capitalization | 12 each | Lowercase and log the normalization |
| Unrecognized device-trust value | 4 | Default signal to 0 and log the row |

Across the transaction table, 24 rows were removed (12 missing and 12 invalid amounts); duplicate copies were removed, and valid records were retained after standardization. The detailed issue register records 121 row-level actions. The grouped data-quality log reports each issue, rule, and affected-row count.

## Data model and implementation

The SQLite model has three dimensions (`dim_cardholder`, `dim_card`, `dim_merchant`) and a central `fact_transaction` table. Primary keys, foreign keys, positive amount/response checks, and binary indicator checks protect the cleaned model. The Python pipeline uses pandas and NumPy; SQL supplies seven business queries; Matplotlib exports static charts; Plotly and Streamlit power the interactive dashboard.

## Results

| Measure | Generated result |
|---|---:|
| Clean transaction events | 29,976 |
| Total transaction amount | ₹12,06,80,621.72 |
| Fraud events | 250 |
| Fraud rate | 0.8340% |
| Amount on labeled fraud | ₹13,22,163.18 |
| Approved fraud exposure | ₹7,93,620.26 |
| Average / median transaction | ₹4,025.91 / ₹1,490.14 |
| Overall approval rate | 96.43% |

## Observations

- Travel has the highest observed category rate in this generated portfolio (1.43%, 35 of 2,445 events); Electronics is next (1.23%, 17 of 1,385).
- Cardholders in East show the highest regional rate at 0.97% (30 of 3,099 events). West has the lowest observed rate at 0.62% (14 of 2,252).
- August's generated monthly rate is 1.03%, compared with September's 0.59% low. The dataset does not encode a real-world time trend; random variation and the generator's features create this result.
- 60.0% of labeled fraud amount was approved in this run (₹7,93,620.26 of ₹13,22,163.18). This is an illustrative outcome of the generated authorization simulation.

## Dashboard and deliverables

The Streamlit app includes an executive overview, fraud-pattern laboratory, searchable transaction explorer, data-quality control room, repeat-activity and customer-cohort analysis, and a transparent rule-score sandbox. Shared filters cover dates, cardholder region, merchant category, channel, authorization state, transaction amount, and a fraud-only switch. Views include time trends, category/channel comparisons, fraud typologies, hour/day activity, amount distributions, record exports, and cleaning-audit inspection. Its palette follows Streamlit's built-in system, light, and dark modes.

## Testing

`tests/test_pipeline.py` checks unique keys, required fields, valid ranges, dimension-key matches, audit records, and Python/SQLite total agreement. The README lists commands to run the pipeline and test suite.

## Limitations

The fraud rate, category/region ranking, risk factors, and authorization behavior come from designed synthetic distributions. They are not inferred from real payment history and should not be used to target actual merchants or customers. No fraud classifier is trained; no cost-sensitive alert threshold, chargeback lifecycle, network effects, or operational workflow is modeled.

## Conclusion

Aegis demonstrates a complete and auditable analytics workflow on a newly created, deterministic dataset. Its value is instructional: the project makes data assumptions, cleaning choices, query logic, and dashboard metrics inspectable from source CSV through final visualization.

## References

- Python — https://www.python.org/
- pandas — https://pandas.pydata.org/
- NumPy — https://numpy.org/
- SQLite — https://www.sqlite.org/
- Plotly — https://plotly.com/python/
- Streamlit — https://streamlit.io/
