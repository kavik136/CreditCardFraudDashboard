"""Create KPI JSON and publication-style static charts from clean data."""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
CLEAN = ROOT / "data" / "clean"
OUT = ROOT / "outputs"


def analyze() -> dict:
    OUT.mkdir(parents=True, exist_ok=True)
    tx = pd.read_csv(CLEAN / "transactions.csv", parse_dates=["transaction_ts"])
    merchants = pd.read_csv(CLEAN / "merchants.csv")
    cards = pd.read_csv(CLEAN / "cards.csv")
    holders = pd.read_csv(CLEAN / "cardholders.csv")
    df = tx.merge(merchants[["merchant_id", "merchant_category", "merchant_region"]], on="merchant_id", validate="many_to_one")
    df = df.merge(cards[["card_id", "cardholder_id"]], on="card_id", validate="many_to_one")
    df = df.merge(holders[["cardholder_id", "home_region"]], on="cardholder_id", validate="many_to_one")
    fraud = df[df.is_fraud == 1]
    month = df.transaction_ts.dt.tz_convert(None).dt.to_period("M").astype(str)
    approved_fraud = fraud[fraud.authorization_status == "approved"]
    kpis = {
        "data_notice": "Generated project portfolio; not suitable for real payment decisions.",
        "period_start": df.transaction_ts.min().isoformat(),
        "period_end": df.transaction_ts.max().isoformat(),
        "transaction_count": int(len(df)),
        "total_spend_inr": round(float(df.amount_inr.sum()), 2),
        "fraud_count": int(len(fraud)),
        "fraud_rate_pct": round(float(df.is_fraud.mean() * 100), 4),
        "fraud_amount_inr": round(float(fraud.amount_inr.sum()), 2),
        "approved_fraud_exposure_inr": round(float(approved_fraud.amount_inr.sum()), 2),
        "average_transaction_inr": round(float(df.amount_inr.mean()), 2),
        "median_transaction_inr": round(float(df.amount_inr.median()), 2),
        "approval_rate_pct": round(float(df.authorization_status.eq("approved").mean() * 100), 2),
        "unique_cards": int(df.card_id.nunique()),
        "unique_merchants": int(df.merchant_id.nunique()),
        "fraud_typologies": {str(k): int(v) for k, v in fraud.fraud_type.value_counts().items()},
        "monthly": [], "by_region": [], "by_category": [],
    }
    for key, group in df.groupby(month):
        kpis["monthly"].append({"month": key, "transactions": int(len(group)), "fraud_count": int(group.is_fraud.sum()), "fraud_rate_pct": round(float(group.is_fraud.mean() * 100), 4), "spend_inr": round(float(group.amount_inr.sum()), 2)})
    for key, group in df.groupby("home_region"):
        kpis["by_region"].append({"region": key, "transactions": int(len(group)), "fraud_count": int(group.is_fraud.sum()), "fraud_rate_pct": round(float(group.is_fraud.mean() * 100), 4)})
    for key, group in df.groupby("merchant_category"):
        kpis["by_category"].append({"category": key, "transactions": int(len(group)), "fraud_count": int(group.is_fraud.sum()), "fraud_rate_pct": round(float(group.is_fraud.mean() * 100), 4)})
    (OUT / "kpis.json").write_text(json.dumps(kpis, indent=2), encoding="utf-8")

    plt.rcParams.update({"figure.facecolor": "#17151c", "axes.facecolor": "#24212a", "axes.edgecolor": "#48414c", "axes.labelcolor": "#b5a9aa", "text.color": "#f4eee5", "xtick.color": "#b5a9aa", "ytick.color": "#b5a9aa", "grid.color": "#39343f", "font.family": "DejaVu Sans"})
    accent = "#e8b84d"
    # Monthly count and fraud rate.
    monthly = pd.DataFrame(kpis["monthly"])
    fig, ax = plt.subplots(figsize=(11, 5.2))
    ax.bar(monthly.month, monthly.transactions, color="#b8a5d8", label="Transactions", zorder=2)
    ax.set_ylabel("Transactions")
    ax.set_title("Monthly activity and fraud trend", loc="left", fontsize=16, fontweight="bold", pad=18)
    ax.tick_params(axis="x", rotation=35)
    ax.grid(axis="y", alpha=.5, zorder=0)
    ax2 = ax.twinx()
    ax2.plot(monthly.month, monthly.fraud_rate_pct, color=accent, marker="o", linewidth=2.5, label="Fraud rate")
    ax2.set_ylabel("Fraud rate (%)", color=accent)
    ax2.tick_params(axis="y", colors=accent)
    fig.tight_layout()
    fig.savefig(OUT / "monthly_trend.png", dpi=180, bbox_inches="tight")
    plt.close(fig)

    # Customer home region, ordered by rate.
    region = pd.DataFrame(kpis["by_region"]).sort_values("fraud_rate_pct")
    fig, ax = plt.subplots(figsize=(9, 5.2))
    bars = ax.barh(region.region, region.fraud_rate_pct, color="#9dc6a0")
    ax.bar_label(bars, fmt="%.2f%%", padding=5, color="#e8f0fa", fontsize=9)
    ax.set_xlabel("Synthetic fraud rate (%)")
    ax.set_title("Fraud rate by cardholder region", loc="left", fontsize=16, fontweight="bold", pad=18)
    ax.grid(axis="x", alpha=.45)
    fig.tight_layout()
    fig.savefig(OUT / "fraud_by_region.png", dpi=180, bbox_inches="tight")
    plt.close(fig)

    # Merchant category.
    category = pd.DataFrame(kpis["by_category"]).sort_values("fraud_rate_pct")
    fig, ax = plt.subplots(figsize=(10, 6.5))
    bars = ax.barh(category.category, category.fraud_rate_pct, color="#f18472")
    ax.bar_label(bars, fmt="%.2f%%", padding=5, color="#e8f0fa", fontsize=8)
    ax.set_xlabel("Synthetic fraud rate (%)")
    ax.set_title("Fraud rate by merchant category", loc="left", fontsize=16, fontweight="bold", pad=18)
    ax.grid(axis="x", alpha=.45)
    fig.tight_layout()
    fig.savefig(OUT / "fraud_by_category.png", dpi=180, bbox_inches="tight")
    plt.close(fig)
    print(f"Wrote KPI summary and three charts; {len(df):,} cleaned transaction events analyzed.")
    return kpis


if __name__ == "__main__":
    analyze()
