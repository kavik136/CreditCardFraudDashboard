-- Q1: Monthly volume, spend, fraud counts, and fraud rates.
SELECT strftime('%Y-%m', transaction_ts) AS month,
       COUNT(*) AS transaction_count,
       ROUND(SUM(amount_inr), 2) AS total_spend_inr,
       SUM(is_fraud) AS fraud_count,
       ROUND(100.0 * SUM(is_fraud) / COUNT(*), 3) AS fraud_rate_pct
FROM fact_transaction GROUP BY month ORDER BY month;

-- Q2: Channel performance, fraud rate, and approval share.
SELECT channel, COUNT(*) AS transaction_count, SUM(is_fraud) AS fraud_count,
       ROUND(100.0 * SUM(is_fraud) / COUNT(*), 3) AS fraud_rate_pct,
       ROUND(100.0 * SUM(CASE WHEN authorization_status = 'approved' THEN 1 ELSE 0 END) / COUNT(*), 2) AS approval_rate_pct
FROM fact_transaction GROUP BY channel ORDER BY fraud_rate_pct DESC;

-- Q3: Merchant categories ranked by fraud rate (minimum volume 100).
SELECT m.merchant_category, COUNT(*) AS transaction_count, SUM(t.is_fraud) AS fraud_count,
       ROUND(100.0 * SUM(t.is_fraud) / COUNT(*), 3) AS fraud_rate_pct
FROM fact_transaction t JOIN dim_merchant m USING (merchant_id)
GROUP BY m.merchant_category HAVING COUNT(*) >= 100 ORDER BY fraud_rate_pct DESC;

-- Q4: Cardholder regions ranked by fraud rate.
SELECT h.home_region, COUNT(*) AS transaction_count, SUM(t.is_fraud) AS fraud_count,
       ROUND(100.0 * SUM(t.is_fraud) / COUNT(*), 3) AS fraud_rate_pct,
       ROUND(SUM(CASE WHEN t.is_fraud = 1 AND t.authorization_status = 'approved' THEN t.amount_inr ELSE 0 END), 2) AS approved_fraud_exposure_inr
FROM fact_transaction t JOIN dim_card c USING (card_id) JOIN dim_cardholder h USING (cardholder_id)
GROUP BY h.home_region ORDER BY fraud_rate_pct DESC;

-- Q5: Fraud activity by hour and weekday.
SELECT CAST(strftime('%H', transaction_ts) AS INTEGER) AS hour_utc,
       strftime('%w', transaction_ts) AS weekday_num, COUNT(*) AS transaction_count,
       SUM(is_fraud) AS fraud_count,
       ROUND(100.0 * SUM(is_fraud) / COUNT(*), 3) AS fraud_rate_pct
FROM fact_transaction GROUP BY hour_utc, weekday_num ORDER BY weekday_num, hour_utc;

-- Q6: Fraud typology mix and average ticket.
SELECT COALESCE(NULLIF(fraud_type, ''), 'legitimate') AS fraud_type,
       COUNT(*) AS transaction_count, ROUND(AVG(amount_inr), 2) AS average_amount_inr,
       ROUND(SUM(amount_inr), 2) AS total_amount_inr
FROM fact_transaction GROUP BY fraud_type ORDER BY transaction_count DESC;

-- Q7: Month-over-month fraud-rate movement using a window function.
WITH monthly AS (
    SELECT strftime('%Y-%m', transaction_ts) AS month,
           1.0 * SUM(is_fraud) / COUNT(*) AS fraud_rate,
           SUM(is_fraud) AS fraud_count
    FROM fact_transaction GROUP BY month
)
SELECT month, fraud_count, ROUND(100 * fraud_rate, 3) AS fraud_rate_pct,
       ROUND(100 * (fraud_rate - LAG(fraud_rate) OVER (ORDER BY month)), 3) AS rate_change_pp
FROM monthly ORDER BY month;
