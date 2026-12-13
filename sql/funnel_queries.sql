-- ============================================================================
-- E-COMMERCE FUNNEL & CART ABANDONMENT ANALYSIS (SQLite / Standard SQL)
-- ============================================================================

-- 1. OVERALL FUNNEL COUNTS & CONVERSION RATES
WITH stage_counts AS (
    SELECT
        COUNT(DISTINCT CASE WHEN event_type = 'product_view' THEN session_id END) AS product_views,
        COUNT(DISTINCT CASE WHEN event_type = 'add_to_cart' THEN session_id END) AS add_to_carts,
        COUNT(DISTINCT CASE WHEN event_type = 'checkout_start' THEN session_id END) AS checkouts_started,
        COUNT(DISTINCT CASE WHEN event_type = 'purchase' THEN session_id END) AS purchases
    FROM events
)
SELECT
    product_views,
    add_to_carts,
    checkouts_started,
    purchases,
    ROUND(100.0 * add_to_carts / product_views, 2) AS view_to_cart_pct,
    ROUND(100.0 * checkouts_started / add_to_carts, 2) AS cart_to_checkout_pct,
    ROUND(100.0 * purchases / checkouts_started, 2) AS checkout_to_purchase_pct,
    ROUND(100.0 * purchases / product_views, 2) AS overall_conversion_pct
FROM stage_counts;

-- 2. FUNNEL BREAKDOWN BY DEVICE (Desktop vs Mobile vs Tablet)
SELECT
    device,
    COUNT(DISTINCT CASE WHEN event_type = 'product_view' THEN session_id END) AS views,
    COUNT(DISTINCT CASE WHEN event_type = 'add_to_cart' THEN session_id END) AS carts,
    COUNT(DISTINCT CASE WHEN event_type = 'checkout_start' THEN session_id END) AS checkouts,
    COUNT(DISTINCT CASE WHEN event_type = 'purchase' THEN session_id END) AS purchases,
    ROUND(100.0 * COUNT(DISTINCT CASE WHEN event_type = 'purchase' THEN session_id END) /
          COUNT(DISTINCT CASE WHEN event_type = 'product_view' THEN session_id END), 2) AS conversion_rate_pct
FROM events
GROUP BY device
ORDER BY conversion_rate_pct DESC;

-- 3. CHECKOUT DROP-OFF BY PAYMENT METHOD
SELECT
    payment_method,
    COUNT(DISTINCT CASE WHEN event_type = 'checkout_start' THEN session_id END) AS checkouts,
    COUNT(DISTINCT CASE WHEN event_type = 'purchase' THEN session_id END) AS purchases,
    ROUND(100.0 * (COUNT(DISTINCT CASE WHEN event_type = 'checkout_start' THEN session_id END) -
                   COUNT(DISTINCT CASE WHEN event_type = 'purchase' THEN session_id END)) /
          COUNT(DISTINCT CASE WHEN event_type = 'checkout_start' THEN session_id END), 2) AS checkout_dropoff_pct
FROM events
WHERE payment_method IS NOT NULL
GROUP BY payment_method
ORDER BY checkout_dropoff_pct DESC;

-- 4. REVENUE LOST IN ABANDONED CARTS
WITH cart_sessions AS (
    SELECT DISTINCT session_id, cart_value_inr
    FROM events
    WHERE event_type = 'add_to_cart'
),
purchased_sessions AS (
    SELECT DISTINCT session_id
    FROM events
    WHERE event_type = 'purchase'
)
SELECT
    COUNT(c.session_id) AS abandoned_carts,
    ROUND(SUM(c.cart_value_inr), 2) AS lost_revenue_inr,
    ROUND(AVG(c.cart_value_inr), 2) AS avg_abandoned_cart_inr
FROM cart_sessions c
LEFT JOIN purchased_sessions p ON c.session_id = p.session_id
WHERE p.session_id IS NULL;
