"""Generate a deterministic, realistic-style synthetic card portfolio."""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
SEED = 20261212
TRANSACTION_COUNT = 30_000

STATE_REGION = {
    "Andhra Pradesh": "South", "Arunachal Pradesh": "Northeast", "Assam": "Northeast", "Bihar": "East",
    "Chhattisgarh": "Central", "Goa": "West", "Gujarat": "West", "Haryana": "North", "Himachal Pradesh": "North",
    "Jharkhand": "East", "Karnataka": "South", "Kerala": "South", "Madhya Pradesh": "Central", "Maharashtra": "West",
    "Manipur": "Northeast", "Meghalaya": "Northeast", "Mizoram": "Northeast", "Nagaland": "Northeast", "Odisha": "East",
    "Punjab": "North", "Rajasthan": "North", "Sikkim": "Northeast", "Tamil Nadu": "South", "Telangana": "South",
    "Tripura": "Northeast", "Uttar Pradesh": "North", "Uttarakhand": "North", "West Bengal": "East",
}
STATES = list(STATE_REGION)
CATEGORIES = ["Grocery", "Gas & Fuel", "Dining", "Travel", "Digital Goods", "Electronics", "Department Store", "Pharmacy", "Entertainment", "Utilities", "Professional Services"]
CATEGORY_WEIGHTS = np.array([.16, .10, .14, .07, .08, .07, .11, .08, .06, .07, .06])
CATEGORY_MEAN = {"Grocery": 850, "Gas & Fuel": 1600, "Dining": 900, "Travel": 12000, "Digital Goods": 700, "Electronics": 12000, "Department Store": 2000, "Pharmacy": 600, "Entertainment": 1200, "Utilities": 1600, "Professional Services": 4000}


def _choice(rng: np.random.Generator, values: list[str], size: int, p=None) -> np.ndarray:
    return rng.choice(values, size=size, p=p)


def generate() -> dict[str, pd.DataFrame]:
    rng = np.random.default_rng(SEED)

    n_customers, n_cards, n_merchants = 3_600, 4_200, 560
    states = _choice(rng, STATES, n_customers)
    customer_tenure = np.clip(rng.gamma(3.0, 28.0, n_customers).astype(int), 1, 240)
    cardholders = pd.DataFrame({
        "cardholder_id": [f"CH{i:06d}" for i in range(1, n_customers + 1)],
        "home_state": states,
        "home_region": [STATE_REGION[s] for s in states],
        "age_band": _choice(rng, ["18–24", "25–34", "35–44", "45–54", "55–64", "65+"], n_customers, [.10, .22, .24, .19, .15, .10]),
        "tenure_months": customer_tenure,
        "customer_segment": _choice(rng, ["New", "Core", "Established", "Premium"], n_customers, [.12, .38, .36, .14]),
    })

    holder_idx = rng.integers(0, n_customers, n_cards)
    product = _choice(rng, ["Classic", "Cashback", "Rewards", "Travel"], n_cards, [.30, .31, .28, .11])
    cards = pd.DataFrame({
        "card_id": [f"CD{i:06d}" for i in range(1, n_cards + 1)],
        "cardholder_id": cardholders.cardholder_id.to_numpy()[holder_idx],
        "product_type": product,
        "credit_limit_inr": np.round(np.clip(rng.lognormal(12.65, .55, n_cards), 50_000, 2_500_000), 2),
        "account_age_months": np.clip(rng.gamma(2.4, 19, n_cards).astype(int), 1, 180),
        "risk_tier": _choice(rng, ["Low", "Standard", "Elevated"], n_cards, [.21, .67, .12]),
    })

    merchant_countries = _choice(rng, ["IN", "US", "AE", "GB", "SG", "CA"], n_merchants, [.94, .02, .015, .012, .008, .005])
    merchant_states = _choice(rng, STATES, n_merchants)
    merchant_states = np.where(merchant_countries == "IN", merchant_states, "INTL")
    merchants = pd.DataFrame({
        "merchant_id": [f"ME{i:05d}" for i in range(1, n_merchants + 1)],
        "merchant_name": [f"{rng.choice(['Northstar', 'Blue Oak', 'Cedar Point', 'Summit', 'Harbor', 'Pioneer', 'Evergreen', 'Metro'])} {rng.choice(['Market', 'Retail', 'Digital', 'Services', 'Stores', 'Supply'])} {i:03d}" for i in range(1, n_merchants + 1)],
        "merchant_category": _choice(rng, CATEGORIES, n_merchants, CATEGORY_WEIGHTS),
        "merchant_state": merchant_states,
        "merchant_region": [STATE_REGION.get(s, "International") for s in merchant_states],
        "merchant_country": merchant_countries,
        "merchant_size": _choice(rng, ["Small business", "Mid-market", "Enterprise"], n_merchants, [.56, .32, .12]),
    })

    # Heavy-tailed popularity creates repeat card and merchant activity.
    card_weights = rng.pareto(1.45, n_cards) + 1
    card_weights /= card_weights.sum()
    merchant_weights = rng.pareto(1.65, n_merchants) + 1
    merchant_weights /= merchant_weights.sum()
    card_idx = rng.choice(n_cards, TRANSACTION_COUNT, p=card_weights)
    merchant_idx = rng.choice(n_merchants, TRANSACTION_COUNT, p=merchant_weights)
    category = merchants.merchant_category.to_numpy()[merchant_idx]

    # A year of UTC activity with weekday/weekend and hour-of-day effects.
    days = rng.integers(0, 365, TRANSACTION_COUNT)
    hour_probs = np.array([.014, .007, .004, .003, .004, .009, .024, .047, .065, .064, .060, .063,
                           .067, .065, .064, .066, .070, .078, .083, .079, .067, .049, .033, .020])
    hour_probs /= hour_probs.sum()
    hours = rng.choice(np.arange(24), TRANSACTION_COUNT, p=hour_probs)
    minutes = rng.integers(0, 60, TRANSACTION_COUNT)
    seconds = rng.integers(0, 60, TRANSACTION_COUNT)
    timestamps = pd.Timestamp("2025-01-01", tz="UTC") + pd.to_timedelta(days, unit="D") + pd.to_timedelta(hours, unit="h") + pd.to_timedelta(minutes, unit="m") + pd.to_timedelta(seconds, unit="s")

    channel = _choice(rng, ["chip", "contactless", "e_commerce", "manual_entry", "mobile_wallet"], TRANSACTION_COUNT, [.34, .26, .22, .045, .135])
    entry_lookup = {"chip": "EMV", "contactless": "NFC", "e_commerce": "tokenized", "manual_entry": "keyed", "mobile_wallet": "wallet_token"}
    entry_mode = np.array([entry_lookup[v] for v in channel])
    amount = np.array([rng.lognormal(np.log(CATEGORY_MEAN[c]), .85) for c in category])
    amount = np.round(np.clip(amount, 1.0, 300_000.0), 2)
    countries = merchants.merchant_country.to_numpy()[merchant_idx]
    # The cardholder portfolio is India-based, so any merchant outside India
    # is cross-border. Keep this consistent with the `IN` domestic merchant mix.
    international = (countries != "IN").astype(int)
    trusted = (rng.random(TRANSACTION_COUNT) < np.where(np.isin(channel, ["e_commerce", "manual_entry"]), .73, .94)).astype(int)
    local_hour = hours

    # A probabilistic risk process, not a deterministic threshold. Factors overlap
    # intentionally so no one field perfectly reveals every fraud label.
    log_odds = (-5.25 + .68 * (channel == "e_commerce") + .38 * (channel == "manual_entry")
                + .95 * international + .52 * (trusted == 0) + .48 * ((local_hour <= 5) | (local_hour >= 23))
                + .30 * (amount > 25_000) + .34 * np.isin(category, ["Digital Goods", "Electronics", "Travel"]))
    fraud_probability = 1 / (1 + np.exp(-log_odds))
    fraud = (rng.random(TRANSACTION_COUNT) < fraud_probability).astype(int)
    fraud_type = np.full(TRANSACTION_COUNT, "", dtype=object)
    type_names = np.array(["account_takeover", "card_not_present", "cross_border_anomaly", "lost_or_stolen", "merchant_dispute"])
    for i in np.flatnonzero(fraud):
        scores = np.array([.28 + .15 * (trusted[i] == 0), .25 + .15 * (channel[i] == "e_commerce"),
                           .12 + .38 * international[i], .16 + .12 * (channel[i] != "e_commerce"), .19])
        fraud_type[i] = rng.choice(type_names, p=scores / scores.sum())

    # Fraud is more likely to decline, while a material share is still approved.
    approval = np.where(fraud == 1, .68, .965)
    u = rng.random(TRANSACTION_COUNT)
    status = np.where(u < approval, "approved", np.where(u < approval + .025, "reversed", "declined"))
    response = np.clip(rng.lognormal(5.95, .45, TRANSACTION_COUNT).astype(int) + fraud * rng.integers(15, 220, TRANSACTION_COUNT), 80, 2_500)

    transactions = pd.DataFrame({
        "transaction_id": [f"TX{i:09d}" for i in range(1, TRANSACTION_COUNT + 1)],
        "card_id": cards.card_id.to_numpy()[card_idx],
        "merchant_id": merchants.merchant_id.to_numpy()[merchant_idx],
        "transaction_ts": timestamps.astype(str),
        "amount_inr": amount,
        "channel": channel,
        "entry_mode": entry_mode,
        "is_international": international,
        "device_trusted": trusted,
        "authorization_status": status,
        "is_fraud": fraud,
        "fraud_type": fraud_type,
        "response_time_ms": response,
    })

    return {"cardholders": cardholders, "cards": cards, "merchants": merchants, "transactions": transactions}


def inject_quality_issues(tables: dict[str, pd.DataFrame]) -> tuple[dict[str, pd.DataFrame], dict]:
    """Inject small, reproducible, explicitly documented source-data defects."""
    rng = np.random.default_rng(SEED + 1)
    result = {name: frame.copy() for name, frame in tables.items()}
    tx = result["transactions"]
    defects = []

    duplicate_rows = tx.sample(n=45, random_state=SEED).copy()
    tx = pd.concat([tx, duplicate_rows], ignore_index=True)
    defects.append({"issue": "Exact duplicate transaction records", "target": "transactions", "injected_rows": len(duplicate_rows), "handling": "Keep the first copy by transaction_id and record the duplicate."})

    missing_idx = rng.choice(tx.index[:TRANSACTION_COUNT], 36, replace=False)
    for col in ["amount_inr", "channel", "authorization_status"]:
        ix = missing_idx[:12]
        tx.loc[ix, col] = np.nan
        defects.append({"issue": f"Missing {col}", "target": "transactions", "injected_rows": len(ix), "handling": "Remove rows missing a critical amount; map missing categorical values to 'unknown'."})

    invalid_amount_idx = rng.choice(np.setdiff1d(tx.index[:TRANSACTION_COUNT], missing_idx[:12]), 12, replace=False)
    tx.loc[invalid_amount_idx, "amount_inr"] = -np.round(rng.uniform(100, 5_000, len(invalid_amount_idx)), 2)
    defects.append({"issue": "Negative transaction amount", "target": "transactions", "injected_rows": len(invalid_amount_idx), "handling": "Exclude invalid non-positive amounts and record the rows."})

    variant_idx = rng.choice(tx.index[:TRANSACTION_COUNT], 24, replace=False)
    for idx in variant_idx[:12]:
        tx.loc[idx, "channel"] = str(tx.loc[idx, "channel"]).upper()
    for idx in variant_idx[12:]:
        tx.loc[idx, "authorization_status"] = str(tx.loc[idx, "authorization_status"]).upper()
    defects.append({"issue": "Inconsistent category capitalization", "target": "transactions", "injected_rows": len(variant_idx), "handling": "Trim and standardize case for categorical fields."})

    malformed_idx = rng.choice(np.setdiff1d(tx.index[:TRANSACTION_COUNT], missing_idx[:12]), 9, replace=False)
    tx["is_international"] = tx["is_international"].astype(object)
    tx["device_trusted"] = tx["device_trusted"].astype(object)
    tx.loc[malformed_idx[:5], "is_international"] = "yes"
    tx.loc[malformed_idx[5:], "device_trusted"] = "unknown"
    defects.append({"issue": "Invalid binary indicator text", "target": "transactions", "injected_rows": len(malformed_idx), "handling": "Map yes/no values to 1/0; default unrecognized signal to unknown (0) and log."})

    result["transactions"] = tx
    return result, {"seed": SEED, "base_transaction_count": TRANSACTION_COUNT, "defects": defects}


def main() -> None:
    RAW.mkdir(parents=True, exist_ok=True)
    base = generate()
    raw, manifest = inject_quality_issues(base)
    for name, frame in raw.items():
        frame.to_csv(RAW / f"{name}.csv", index=False)
    (RAW / "generation_manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"Generated {len(base['transactions']):,} base transactions (fraud rate {base['transactions']['is_fraud'].mean():.2%}).")
    print(f"Wrote raw tables and {len(manifest['defects'])} documented defect types to {RAW}")


if __name__ == "__main__":
    main()
