"""Integrity checks for generated clean outputs (run with python -m pytest)."""
from pathlib import Path
import json
import runpy
import sqlite3

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
CLEAN = ROOT / "data" / "clean"
DB = ROOT / "outputs" / "fraud_analytics.db"


def read(name: str) -> pd.DataFrame:
    return pd.read_csv(CLEAN / f"{name}.csv")


def test_primary_keys_are_unique_and_present():
    for name, key in [("cardholders", "cardholder_id"), ("cards", "card_id"), ("merchants", "merchant_id"), ("transactions", "transaction_id")]:
        df = read(name)
        assert df[key].notna().all()
        assert df[key].is_unique


def test_required_transaction_fields_and_ranges():
    tx = read("transactions")
    required = ["transaction_id", "card_id", "merchant_id", "transaction_ts", "amount_inr", "channel", "authorization_status", "is_fraud"]
    assert tx[required].notna().all().all()
    assert (tx.amount_inr > 0).all()
    assert tx.is_fraud.isin([0, 1]).all()
    assert tx.is_international.isin([0, 1]).all()
    assert tx.device_trusted.isin([0, 1]).all()
    assert (tx.response_time_ms > 0).all()


def test_foreign_keys_match_dimensions():
    tx, cards, merchants, holders = read("transactions"), read("cards"), read("merchants"), read("cardholders")
    assert tx.card_id.isin(cards.card_id).all()
    assert tx.merchant_id.isin(merchants.merchant_id).all()
    assert cards.cardholder_id.isin(holders.cardholder_id).all()


def test_international_flag_matches_india_based_portfolio():
    tx, merchants = read("transactions"), read("merchants")
    joined = tx.merge(merchants[["merchant_id", "merchant_country"]], on="merchant_id", validate="many_to_one")
    domestic_flags = joined.loc[joined.merchant_country.eq("IN"), "is_international"]
    foreign_flags = joined.loc[joined.merchant_country.ne("IN"), "is_international"]
    # A handful of malformed source flags are deliberately injected and audited.
    assert domestic_flags.mean() < 0.005
    assert foreign_flags.mean() > 0.995


def test_generator_is_reproducible_with_fixed_seed():
    generate = runpy.run_path(str(ROOT / "src" / "01_generate_data.py"))["generate"]
    first, second = generate(), generate()
    assert first.keys() == second.keys()
    for table in first:
        pd.testing.assert_frame_equal(first[table], second[table])


def test_cleaning_audit_files_are_populated():
    issues = pd.read_csv(CLEAN / "issues_register.csv")
    quality = pd.read_csv(CLEAN / "data_quality_log.csv")
    assert len(issues) > 0
    assert {"issue", "rule_applied", "rows_affected"}.issubset(quality.columns)
    assert issues[["source_file", "source_row", "issue", "rule_applied", "action"]].notna().all().all()


def test_python_and_sql_transaction_totals_agree():
    tx = read("transactions")
    with sqlite3.connect(DB) as conn:
        count, spend, frauds = conn.execute("SELECT COUNT(*), SUM(amount_inr), SUM(is_fraud) FROM fact_transaction").fetchone()
    assert count == len(tx)
    assert round(spend, 2) == round(tx.amount_inr.sum(), 2)
    assert frauds == int(tx.is_fraud.sum())


def test_kpi_summary_matches_clean_transactions():
    tx = read("transactions")
    kpis = json.loads((ROOT / "outputs" / "kpis.json").read_text(encoding="utf-8"))
    approved_fraud = tx.loc[tx.is_fraud.eq(1) & tx.authorization_status.eq("approved"), "amount_inr"].sum()
    assert kpis["transaction_count"] == len(tx)
    assert kpis["fraud_count"] == int(tx.is_fraud.sum())
    assert kpis["total_spend_inr"] == round(tx.amount_inr.sum(), 2)
    assert kpis["approved_fraud_exposure_inr"] == round(approved_fraud, 2)
