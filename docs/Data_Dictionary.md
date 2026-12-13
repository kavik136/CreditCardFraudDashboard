# Data Dictionary

All records are programmatically generated. `data/raw/` contains injected quality defects; fields below describe the intended cleaned schema. Currency is INR (Indian rupees).

## `cardholders.csv`

| Column | Type | Meaning / rule | Example |
|---|---|---|---|
| cardholder_id | string | Synthetic stable customer key | CH000001 |
| home_state | string | Indian state name | Maharashtra |
| home_region | string | Indian regional grouping | West |
| age_band | string | Coarse age band; no exact birth date | 35–44 |
| tenure_months | integer | Months since synthetic relationship began | 42 |
| customer_segment | string | Synthetic portfolio segment | Established |

## `cards.csv`

| Column | Type | Meaning / rule | Example |
|---|---|---|---|
| card_id | string | Synthetic token-like key, not a PAN | CD000001 |
| cardholder_id | string | Foreign key to cardholders | CH000001 |
| product_type | string | Consumer product tier | Rewards |
| credit_limit_inr | decimal | Positive portfolio credit limit in Indian rupees | 350000.00 |
| account_age_months | integer | Months since this card was issued | 28 |
| risk_tier | string | Synthetic baseline portfolio tier | Standard |

## `merchants.csv`

| Column | Type | Meaning / rule | Example |
|---|---|---|---|
| merchant_id | string | Synthetic merchant key | ME00001 |
| merchant_name | string | Generated business-style name | Northstar Market 042 |
| merchant_category | string | Merchant category | Grocery |
| merchant_state | string | Indian state name, or INTL for foreign merchants | Maharashtra |
| merchant_region | string | Indian regional grouping, or International | West |
| merchant_country | string | Merchant country code | IN |
| merchant_size | string | Approximate synthetic merchant tier | Mid-market |

## `transactions.csv`

| Column | Type | Meaning / rule | Example |
|---|---|---|---|
| transaction_id | string | Unique transaction event key | TX000000001 |
| card_id | string | Foreign key to cards | CD000001 |
| merchant_id | string | Foreign key to merchants | ME000001 |
| transaction_ts | ISO-8601 string | UTC transaction timestamp | 2025-06-12T14:24:18Z |
| amount_inr | decimal | Positive billed amount in Indian rupees | 1240.00 |
| channel | string | Payment channel | e_commerce |
| entry_mode | string | Card-entry method | EMV |
| is_international | integer | 1 if merchant country is outside India (IN); otherwise 0 | 0 |
| device_trusted | integer | 0/1 synthetic device signal | 1 |
| authorization_status | string | approved, declined, or reversed | approved |
| is_fraud | integer | Synthetic ground-truth label, 0/1 | 0 |
| fraud_type | string/null | Synthetic typology when labeled fraudulent | account_takeover |
| response_time_ms | integer | Simulated authorization response duration | 482 |
