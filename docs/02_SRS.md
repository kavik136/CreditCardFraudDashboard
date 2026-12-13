# Software Requirements Specification

## 1. Introduction

This project generates and analyzes a synthetic credit-card portfolio to demonstrate a reproducible fraud-pattern analytics workflow. Its outputs support learning and review, not real payment decisions.

## 2. Overall description

**Users:** student/developer, project evaluator, and dashboard viewer.  
**Operating assumptions:** Python 3.10+, local filesystem, and a browser for the local Streamlit app.  
**Constraints:** no real cardholder data; no ML classifier; no network dependency at runtime; generated outputs are reproducible from a fixed seed.

## 3. Functional requirements

| ID | Requirement | Priority |
|---|---|---|
| FR1 | Generate linked cardholder, card, merchant, and transaction CSVs with a fixed random seed. | Must |
| FR2 | Include a fraud label and interpretable synthetic fraud typologies with realistic class imbalance. | Must |
| FR3 | Inject and document duplicate, missing, invalid, and inconsistent source values. | Must |
| FR4 | Clean raw CSVs and write a row-level issue register plus aggregate quality log. | Must |
| FR5 | Load clean tables into SQLite using documented primary/foreign keys and constraints. | Must |
| FR6 | Answer seven business questions in SQL and export their result tables. | Should |
| FR7 | Calculate KPIs and create monthly, regional, and category charts. | Must |
| FR8 | Provide filterable dashboard views for overview, fraud patterns, transaction search, and quality. | Must |
| FR9 | Check unique keys, required values, ranges, joins, and SQL/Python totals. | Should |
| FR10 | Analyze same-card transactions within a 15-minute window and compare customer segments. | Should |
| FR11 | Let reviewers inspect precision, recall, alert volume, and approved exposure under a transparent rule-score threshold. | Should |

## 4. Non-functional requirements

| ID | Requirement | Measure |
|---|---|---|
| NFR1 | Reproducibility | Same seed and code produce the same generated records. |
| NFR2 | Data privacy | No real PAN, account number, customer name, or external data source is used. |
| NFR3 | Traceability | Every cleaning action is represented in issue register or quality log. |
| NFR4 | Usability | A first-time user can launch the local dashboard with README steps. |
| NFR5 | Responsiveness | Dashboard filtering works on generated data on a typical laptop. |
| NFR6 | Interpretability | KPI definitions, units, denominator, and synthetic-data caveat are documented. |
| NFR7 | Theme consistency | Dashboard styling follows the built-in system, light, and dark modes without a second appearance control. |

## 5. Data requirements

Four CSV tables: `cardholders`, `cards`, `merchants`, and `transactions`. Transaction IDs are unique after cleaning. Every clean transaction links to one card and merchant; every card links to one cardholder. Fraud is a synthetic binary outcome with an optional fraud type.

## 6. Acceptance criteria

- One command generates raw CSVs deterministically with more than 25,000 transactions before injected defects.
- Cleaning outputs all four clean CSVs, a row-level issue register, and a quality log.
- SQLite loads successfully and seven SQL result CSVs are produced.
- KPI JSON and three labeled static charts are generated.
- Streamlit offers all six documented workspaces, shared filters, and built-in theme support.
- The integrity suite passes after running the documented pipeline.
