"""
E-Commerce Funnel & Cart Abandonment Analysis
Run this file directly in VS Code (Run Python File) after installing pandas & matplotlib:
    pip install pandas matplotlib
"""

import os
import sqlite3
import pandas as pd
import matplotlib.pyplot as plt

# Ensure outputs folder exists
os.makedirs("outputs", exist_ok=True)

print("1. Loading dataset...")
df = pd.read_csv("data/ecommerce_events.csv")
df["event_timestamp"] = pd.to_datetime(df["event_timestamp"])

# Basic data cleaning
df = df.drop_duplicates(subset=["session_id", "event_type"])
print(f"Total clean events loaded: {len(df):,}")
print(f"Total unique sessions: {df['session_id'].nunique():,}\n")

# 2. Load into local SQLite database (no setup needed!)
conn = sqlite3.connect("outputs/ecommerce.db")
df.to_sql("events", conn, if_exists="replace", index=False)
print("2. Loaded data into SQLite database: outputs/ecommerce.db\n")

# 3. Run SQL Funnel Analysis
overall_funnel_sql = """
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
"""
funnel_df = pd.read_sql_query(overall_funnel_sql, conn)
print("=== OVERALL FUNNEL SUMMARY ===")
print(funnel_df.to_string(index=False))
print()

# 4. Funnel Breakdown by Device
device_sql = """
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
"""
device_df = pd.read_sql_query(device_sql, conn)
print("=== CONVERSION BY DEVICE ===")
print(device_df.to_string(index=False))
print()

# 5. Checkout Drop-off by Payment Method
payment_sql = """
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
"""
payment_df = pd.read_sql_query(payment_sql, conn)
print("=== CHECKOUT DROP-OFF BY PAYMENT METHOD ===")
print(payment_df.to_string(index=False))
print()

# 6. Abandoned Cart Revenue Impact
abandoned_sql = """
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
"""
abandoned_df = pd.read_sql_query(abandoned_sql, conn)
print("=== ABANDONED CART REVENUE IMPACT ===")
print(abandoned_df.to_string(index=False))
print()

# Export summary CSVs for Power BI / Tableau
funnel_df.to_csv("outputs/summary_overall_funnel.csv", index=False)
device_df.to_csv("outputs/summary_by_device.csv", index=False)
payment_df.to_csv("outputs/summary_by_payment.csv", index=False)

# 7. Generate Charts
# Chart 1: Overall Funnel Bar Chart
stages = ["Product View", "Add to Cart", "Checkout Start", "Purchase"]
counts = [
    funnel_df["product_views"].iloc[0],
    funnel_df["add_to_carts"].iloc[0],
    funnel_df["checkouts_started"].iloc[0],
    funnel_df["purchases"].iloc[0],
]

plt.figure(figsize=(8, 5))
bars = plt.bar(stages, counts, color=["#2b5c8f", "#3d7ab8", "#5899d4", "#2e8b57"])
plt.title("E-Commerce Conversion Funnel (Sessions)", fontsize=13, fontweight="bold")
plt.ylabel("Unique Sessions")
plt.grid(axis="y", linestyle="--", alpha=0.5)
for bar in bars:
    yval = bar.get_height()
    plt.text(bar.get_x() + bar.get_width()/2, yval + 60, f"{yval:,}", ha="center", fontweight="bold")
plt.tight_layout()
plt.savefig("outputs/funnel_chart.png", dpi=150)
plt.close()

# Chart 2: Conversion Rate by Device
plt.figure(figsize=(7, 4.5))
bars2 = plt.bar(device_df["device"], device_df["conversion_rate_pct"], color=["#2e8b57", "#d9822b", "#4a77a8"])
plt.title("Overall Conversion Rate (%) by Device", fontsize=13, fontweight="bold")
plt.ylabel("Conversion Rate (%)")
plt.ylim(0, max(device_df["conversion_rate_pct"]) + 6)
plt.grid(axis="y", linestyle="--", alpha=0.5)
for bar in bars2:
    yval = bar.get_height()
    plt.text(bar.get_x() + bar.get_width()/2, yval + 0.5, f"{yval:.1f}%", ha="center", fontweight="bold")
plt.tight_layout()
plt.savefig("outputs/device_conversion_chart.png", dpi=150)
plt.close()

conn.close()
print("Done! Check the 'outputs/' folder for charts, SQLite DB, and summary CSVs.")
