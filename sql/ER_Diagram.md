# Entity relationship model

```mermaid
erDiagram
  CARDHOLDERS ||--o{ CARDS : owns
  CARDS ||--o{ TRANSACTIONS : used_for
  MERCHANTS ||--o{ TRANSACTIONS : receives
  CARDHOLDERS {
    string cardholder_id PK
    string home_state
    string home_region
    string age_band
    int tenure_months
    string customer_segment
  }
  CARDS {
    string card_id PK
    string cardholder_id FK
    string product_type
    decimal credit_limit_inr
    int account_age_months
    string risk_tier
  }
  MERCHANTS {
    string merchant_id PK
    string merchant_category
    string merchant_state
    string merchant_country
    string merchant_size
  }
  TRANSACTIONS {
    string transaction_id PK
    string card_id FK
    string merchant_id FK
    datetime transaction_ts
    decimal amount_inr
    string channel
    int is_fraud
    string fraud_type
  }
```
