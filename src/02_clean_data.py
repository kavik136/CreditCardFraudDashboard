"""Clean generated source files while keeping row-level and summary audit logs."""
from __future__ import annotations

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
CLEAN = ROOT / "data" / "clean"


def clean_all() -> tuple[dict[str, pd.DataFrame], pd.DataFrame, pd.DataFrame]:
    CLEAN.mkdir(parents=True, exist_ok=True)
    issues: list[dict] = []

    def log(file: str, row: int, txid, issue: str, rule: str, action: str) -> None:
        issues.append({"source_file": f"{file}.csv", "source_row": int(row), "transaction_id": txid or "", "issue": issue, "rule_applied": rule, "action": action})

    raw: dict[str, pd.DataFrame] = {}
    for name in ["cardholders", "cards", "merchants", "transactions"]:
        frame = pd.read_csv(RAW / f"{name}.csv", dtype=str, keep_default_na=False)
        frame["_source_row"] = range(2, len(frame) + 2)
        raw[name] = frame

    # Standardize dimension text and validate primary keys.
    for name, key in [("cardholders", "cardholder_id"), ("cards", "card_id"), ("merchants", "merchant_id")]:
        df = raw[name]
        for col in df.columns:
            if col != "_source_row":
                df[col] = df[col].astype(str).str.strip()
        before = len(df)
        duplicates = df.duplicated(key, keep="first")
        for _, row in df.loc[duplicates].iterrows():
            log(name, row["_source_row"], "", f"Duplicate {key}", f"Keep first row per {key}", "row removed")
        df = df.loc[~duplicates].copy()
        missing_key = df[key].eq("")
        for _, row in df.loc[missing_key].iterrows():
            log(name, row["_source_row"], "", f"Missing {key}", f"Require non-empty {key}", "row removed")
        df = df.loc[~missing_key].copy()
        df = df.drop(columns="_source_row")
        raw[name] = df

    tx = raw["transactions"].copy()
    for idx, row in tx.iterrows():
        for col in ["channel", "authorization_status", "fraud_type"]:
            val = str(row[col]).strip()
            normalized = val.lower()
            if val != normalized:
                tx.at[idx, col] = normalized
                log("transactions", row["_source_row"], row["transaction_id"], f"Inconsistent capitalization in {col}", "Trim whitespace and lowercase categorical values", "value standardized")

    # Categorical blanks are retained as an explicit unknown category.
    for col in ["channel", "authorization_status"]:
        blank = tx[col].astype(str).str.strip().eq("")
        for idx in tx.index[blank]:
            row = tx.loc[idx]
            log("transactions", row["_source_row"], row["transaction_id"], f"Missing {col}", f"Replace missing {col} with unknown", "value replaced")
        tx.loc[blank, col] = "unknown"

    amount = pd.to_numeric(tx["amount_inr"].replace("", pd.NA), errors="coerce")
    missing_amount = amount.isna()
    bad_amount = amount.notna() & (amount <= 0)
    for idx in tx.index[missing_amount]:
        row = tx.loc[idx]
        log("transactions", row["_source_row"], row["transaction_id"], "Missing or non-numeric amount_inr", "Require a parseable positive transaction amount", "row removed")
    for idx in tx.index[bad_amount]:
        row = tx.loc[idx]
        log("transactions", row["_source_row"], row["transaction_id"], "Non-positive amount_inr", "Require amount_inr > 0", "row removed")
    tx = tx.loc[~(missing_amount | bad_amount)].copy()
    tx["amount_inr"] = amount.loc[tx.index].astype(float).round(2)

    # Standardize binary indicators and retain malformed values in the audit log.
    for col in ["is_international", "device_trusted", "is_fraud"]:
        original = tx[col].astype(str).str.strip().str.lower()
        mapped = original.map({"1": 1, "1.0": 1, "yes": 1, "true": 1, "y": 1,
                               "0": 0, "0.0": 0, "no": 0, "false": 0, "n": 0, "": 0})
        invalid = mapped.isna()
        for idx in tx.index[invalid]:
            row = tx.loc[idx]
            log("transactions", row["_source_row"], row["transaction_id"], f"Invalid {col} value '{row[col]}'", "Map recognized yes/no values; default unrecognized signal to 0", "value defaulted to 0")
        tx[col] = mapped.fillna(0).astype(int)

    tx["response_time_ms"] = pd.to_numeric(tx["response_time_ms"], errors="coerce")
    bad_response = tx["response_time_ms"].isna() | (tx["response_time_ms"] <= 0)
    for idx in tx.index[bad_response]:
        row = tx.loc[idx]
        log("transactions", row["_source_row"], row["transaction_id"], "Invalid response_time_ms", "Require positive numeric response time", "row removed")
    tx = tx.loc[~bad_response].copy()
    tx["response_time_ms"] = tx["response_time_ms"].astype(int)
    tx["transaction_ts"] = pd.to_datetime(tx["transaction_ts"], utc=True, errors="coerce")
    bad_date = tx["transaction_ts"].isna()
    for idx in tx.index[bad_date]:
        row = tx.loc[idx]
        log("transactions", row["_source_row"], row["transaction_id"], "Invalid transaction timestamp", "Require parseable UTC timestamp", "row removed")
    tx = tx.loc[~bad_date].copy()
    tx["transaction_ts"] = tx["transaction_ts"].dt.strftime("%Y-%m-%dT%H:%M:%SZ")
    tx["fraud_type"] = tx["fraud_type"].replace({"nan": "", "none": ""})

    # Remove repeated event keys after all row-level defect logging.
    duplicates = tx.duplicated("transaction_id", keep="first")
    for idx in tx.index[duplicates]:
        row = tx.loc[idx]
        log("transactions", row["_source_row"], row["transaction_id"], "Duplicate transaction_id", "Keep first row per transaction_id", "row removed")
    tx = tx.loc[~duplicates].copy()

    # Enforce referential integrity transparently.
    card_keys, merchant_keys = set(raw["cards"].card_id), set(raw["merchants"].merchant_id)
    orphan = ~tx.card_id.isin(card_keys) | ~tx.merchant_id.isin(merchant_keys)
    for idx in tx.index[orphan]:
        row = tx.loc[idx]
        log("transactions", row["_source_row"], row["transaction_id"], "Unmatched card or merchant key", "Require valid card and merchant foreign keys", "row removed")
    tx = tx.loc[~orphan].copy()

    clean = {name: df.drop(columns="_source_row", errors="ignore").copy() for name, df in raw.items()}
    clean["transactions"] = tx.drop(columns="_source_row").copy()
    for col in ["tenure_months"]:
        clean["cardholders"][col] = pd.to_numeric(clean["cardholders"][col], errors="coerce").fillna(0).astype(int)
    for col in ["credit_limit_inr", "account_age_months"]:
        clean["cards"][col] = pd.to_numeric(clean["cards"][col], errors="coerce")
    for name, df in clean.items():
        df.to_csv(CLEAN / f"{name}.csv", index=False)

    issue_df = pd.DataFrame(issues, columns=["source_file", "source_row", "transaction_id", "issue", "rule_applied", "action"])
    issue_df.to_csv(CLEAN / "issues_register.csv", index=False)
    if len(issue_df):
        quality = (issue_df.groupby(["issue", "rule_applied", "action"], as_index=False)
                   .agg(rows_affected=("source_row", "count")))
    else:
        quality = pd.DataFrame(columns=["issue", "rule_applied", "action", "rows_affected"])
    quality.to_csv(CLEAN / "data_quality_log.csv", index=False)
    return clean, issue_df, quality


def main() -> None:
    clean, issues, quality = clean_all()
    print("Clean tables:", {name: len(df) for name, df in clean.items()})
    print(f"Recorded {len(issues)} row-level quality events across {len(quality)} issue/rule groups.")


if __name__ == "__main__":
    main()
