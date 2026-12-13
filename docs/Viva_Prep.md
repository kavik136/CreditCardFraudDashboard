# Viva preparation

## Explain the pipeline in plain language

1. `01_generate_data.py` creates fictional customers, cards, merchants, and transaction events from one fixed random seed.
2. It adds a small number of deliberate defects so the cleaning step has visible work to do.
3. `02_clean_data.py` standardizes values, removes invalid or duplicate transaction events, and records each action in two audit files.
4. `03_load_sql.py` creates a SQLite database with three descriptive tables around one transaction fact table.
5. `04_analysis_charts.py` calculates portfolio KPIs and saves JSON plus three PNG charts.
6. `streamlit_app.py` loads the clean CSVs, combines their descriptive fields, applies filters, and draws interactive views.

## Practice questions

1. Why is the dataset synthetic, and what must you disclose when presenting its results?
2. What does the fixed random seed provide?
3. Why are fraud labels strongly imbalanced in the generated portfolio?
4. What does a fraud rate measure, and what denominator does this dashboard use?
5. Why does the star schema keep cardholder and merchant attributes outside the transaction fact table?
6. What is the difference between total labeled fraud amount and approved fraud exposure?
7. How does the issue register differ from the grouped data-quality log?
8. Why are duplicate transaction IDs removed before loading the SQLite fact table?
9. What does the SQL `LAG` window function add to the monthly trend query?
10. Why can these synthetic risk rankings not be used as real-world evidence?
11. How is an international transaction defined for this India-based portfolio?

## Suggested answer for the cross-border flag

The cardholder portfolio is India-based. A transaction is marked international when its merchant country is not `IN`. The flag is generated from the merchant-country field, and the cleaning audit captures deliberately malformed source values.
