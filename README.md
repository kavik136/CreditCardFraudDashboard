# Aegis | Credit Card Fraud Intelligence

An end-to-end, reproducible project for exploring realistic synthetic card transactions and fraud patterns. It generates its own data, records injected data-quality defects, cleans source files, builds a SQLite star schema, creates SQL and chart outputs, and presents an interactive Streamlit dashboard.

> **Data notice:** Every record is synthetic. There is no real card data or personally identifiable information. Results are illustrative and must not be used to make real payment decisions.

## Quick start

Python 3.10 or newer is recommended.

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python src/01_generate_data.py
python src/02_clean_data.py
python src/03_load_sql.py
python src/04_analysis_charts.py
python src/05_export_dictionary.py
streamlit run app/streamlit_app.py
```

Data generation is deterministic (seed `20261212`). The same commands rebuild all generated files.

## Project structure

```text
.
├── app/streamlit_app.py           # Interactive dashboard
├── data/raw/                      # Generated source CSVs
├── data/clean/                    # Clean CSVs, issue register, quality log
├── docs/                          # Synopsis, SRS, data dictionary, final report
├── notebooks/Analysis.ipynb       # Narrative analysis notebook
├── outputs/                       # KPI JSON, charts, query exports, SQLite DB
├── sql/                           # SQLite schema, ER model, business queries
├── src/                           # Generation, cleaning, load, analysis pipeline
└── tests/test_pipeline.py         # Integrity checks
```

## Pipeline

1. Generate cardholders, cards, merchants, and transactions in `data/raw/`.
2. Review injected defects in the issue register and quality log; use cleaned files in `data/clean/`.
3. Create `outputs/fraud_analytics.db` and export seven business query results.
4. Generate `outputs/kpis.json` and static PNG charts.
5. Export `docs/Data_Dictionary.xlsx` with `python src/05_export_dictionary.py`.
6. Launch the dashboard. It reads clean CSVs and supports independent filters across pages.

The six dashboard workspaces include executive KPIs, activity and fraud trends, time/day heatmaps, fraud typology and merchant analyses, a searchable transaction explorer, data-quality monitoring, 15-minute repeat and customer-cohort analysis, and an adjustable transparent rule-score sandbox. Shared filters apply across analytical views.

The app palette follows Streamlit's built-in system, light, or dark theme automatically. Open the app menu's **Settings → Theme** to switch; panels, controls, and chart labels follow the selected mode.

## Synthetic data design

The generator creates a realistic but deliberately simplified **India-focused INR card portfolio** with strong class imbalance, recurring cardholders and merchants, multiple payment channels, time-of-day patterns, approval outcomes, international activity, and explainable fraud typologies. Fraud behavior is probabilistic, so no single feature perfectly identifies every fraud. Raw data includes documented duplicate, missing, malformed, and out-of-range defects for the cleaning exercise.

See [the data dictionary](docs/Data_Dictionary.md), [the synopsis](docs/01_Synopsis.md), and [the SRS](docs/02_SRS.md) for definitions and assumptions.

## Refresh and quality checks

```powershell
python src/01_generate_data.py
python src/02_clean_data.py
python src/03_load_sql.py
python src/04_analysis_charts.py
python src/05_export_dictionary.py
python -m pytest
```

`tests/test_pipeline.py` checks unique keys, required values and ranges, foreign-key coverage, and agreement between Python and SQL totals. Run checks after regenerating or changing the pipeline.

## AI use and limitations

Generative AI assisted with project planning and implementation. All data is programmatically synthesized. This is an educational analytics demonstration, not a trained fraud detection model. It does not model real authorization logic, chargeback timing, or production fraud operations. Synthetic patterns cannot establish real fraud prevalence.

## References

- Python: https://www.python.org/
- pandas: https://pandas.pydata.org/
- Streamlit: https://streamlit.io/
- SQLite: https://www.sqlite.org/
- Plotly: https://plotly.com/python/
