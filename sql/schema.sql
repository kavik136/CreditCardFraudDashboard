PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS dim_cardholder (
    cardholder_id TEXT PRIMARY KEY,
    home_state TEXT NOT NULL,
    home_region TEXT NOT NULL,
    age_band TEXT NOT NULL,
    tenure_months INTEGER NOT NULL CHECK (tenure_months >= 0),
    customer_segment TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS dim_card (
    card_id TEXT PRIMARY KEY,
    cardholder_id TEXT NOT NULL REFERENCES dim_cardholder(cardholder_id),
    product_type TEXT NOT NULL,
    credit_limit_inr REAL NOT NULL CHECK (credit_limit_inr > 0),
    account_age_months INTEGER NOT NULL CHECK (account_age_months >= 0),
    risk_tier TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS dim_merchant (
    merchant_id TEXT PRIMARY KEY,
    merchant_name TEXT NOT NULL,
    merchant_category TEXT NOT NULL,
    merchant_state TEXT NOT NULL,
    merchant_region TEXT NOT NULL,
    merchant_country TEXT NOT NULL,
    merchant_size TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS fact_transaction (
    transaction_id TEXT PRIMARY KEY,
    card_id TEXT NOT NULL REFERENCES dim_card(card_id),
    merchant_id TEXT NOT NULL REFERENCES dim_merchant(merchant_id),
    transaction_ts TEXT NOT NULL,
    amount_inr REAL NOT NULL CHECK (amount_inr > 0),
    channel TEXT NOT NULL,
    entry_mode TEXT NOT NULL,
    is_international INTEGER NOT NULL CHECK (is_international IN (0, 1)),
    device_trusted INTEGER NOT NULL CHECK (device_trusted IN (0, 1)),
    authorization_status TEXT NOT NULL CHECK (authorization_status IN ('approved', 'declined', 'reversed', 'unknown')),
    is_fraud INTEGER NOT NULL CHECK (is_fraud IN (0, 1)),
    fraud_type TEXT NOT NULL,
    response_time_ms INTEGER NOT NULL CHECK (response_time_ms > 0)
);

CREATE INDEX IF NOT EXISTS idx_fact_transaction_ts ON fact_transaction(transaction_ts);
CREATE INDEX IF NOT EXISTS idx_fact_card_id ON fact_transaction(card_id);
CREATE INDEX IF NOT EXISTS idx_fact_merchant_id ON fact_transaction(merchant_id);
CREATE INDEX IF NOT EXISTS idx_fact_fraud ON fact_transaction(is_fraud);
