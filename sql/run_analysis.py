"""
SQL Analysis Runner — Retail E-Commerce
==========================================
Runs SQL-like analysis on the master table using pandas
(no database required). Simulates the SQL queries for portfolio demo.
"""

import pandas as pd
import numpy as np
import os

BASE_DIR = os.path.dirname(os.path.dirname(__file__))
MASTER_PATH = os.path.join(BASE_DIR, 'data', 'cleaned', 'master_table.csv')
REPORT_DIR = os.path.join(BASE_DIR, 'docs')
os.makedirs(REPORT_DIR, exist_ok=True)

df = pd.read_csv(MASTER_PATH, parse_dates=['order_purchase_timestamp', 'order_delivered_timestamp'])

print("=" * 70)
print("📊 RETAIL E-COMMERCE — SQL-STYLE ANALYSIS")
print("=" * 70)

# ── 1. KPI Overview ──
print("\n── 1. KPI OVERVIEW ──")
print(f"Total Revenue:      R$ {df['price'].sum():>14,.2f}")
print(f"Total Freight:      R$ {df['freight_value'].sum():>14,.2f}")
print(f"Total GMV:          R$ {df['total_value'].sum():>14,.2f}")
print(f"Unique Orders:      {df['order_id'].nunique():>14,}")
print(f"Unique Customers:   {df['customer_id'].nunique():>14,}")
print(f"Unique Products:    {df['product_id'].nunique():>14,}")
print(f"Avg Item Price:     R$ {df['price'].mean():>14,.2f}")
print(f"Avg Review Score:   {df['review_score'].mean():>14.2f}")

# ── 2. Revenue by Year ──
print("\n── 2. YEARLY REVENUE & GROWTH ──")
yearly = df.groupby('order_year').agg(
    Revenue=('price', 'sum'),
    Orders=('order_id', 'nunique'),
    Customers=('customer_id', 'nunique'),
    Avg_Review=('review_score', 'mean'),
).reset_index()
yearly['Revenue_Growth_%'] = yearly['Revenue'].pct_change() * 100
yearly['Orders_Growth_%'] = yearly['Orders'].pct_change() * 100
print(yearly.round(1).to_string(index=False))

# ── 3. Revenue by State (Top 10) ──
print("\n── 3. REVENUE BY STATE (Top 10) ──")
state_rev = df.groupby('customer_state').agg(
    Revenue=('price', 'sum'),
    Orders=('order_id', 'nunique'),
    Customers=('customer_id', 'nunique'),
    Avg_Review=('review_score', 'mean'),
).sort_values('Revenue', ascending=False).head(10).reset_index()
state_rev['Revenue_%'] = (state_rev['Revenue'] / state_rev['Revenue'].sum() * 100).round(1)
print(state_rev.round(2).to_string(index=False))

# ── 4. Category Performance ──
print("\n── 4. PRODUCT CATEGORY PERFORMANCE ──")
cat_perf = df.groupby('product_category').agg(
    Revenue=('price', 'sum'),
    Orders=('order_id', 'nunique'),
    Avg_Price=('price', 'mean'),
    Avg_Review=('review_score', 'mean'),
).sort_values('Revenue', ascending=False).reset_index()
print(cat_perf.round(2).head(15).to_string(index=False))

# ── 5. Customer Segmentation ──
print("\n── 5. CUSTOMER SEGMENTATION ──")
cust_agg = df.groupby('customer_id').agg(
    order_count=('order_id', 'nunique'),
    total_spent=('price', 'sum'),
    avg_review=('review_score', 'mean'),
).reset_index()
cust_agg['segment'] = pd.cut(
    cust_agg['order_count'],
    bins=[0, 1, 3, 100],
    labels=['One-time', 'Returning', 'Loyal']
)
seg = cust_agg.groupby('segment', observed=True).agg(
    Count=('customer_id', 'count'),
    Avg_LTV=('total_spent', 'mean'),
    Avg_Review=('avg_review', 'mean'),
).reset_index()
seg['%'] = (seg['Count'] / seg['Count'].sum() * 100).round(1)
print(seg.round(2).to_string(index=False))

# ── 6. Delivery Performance ──
print("\n── 6. DELIVERY PERFORMANCE vs SATISFACTION ──")
delivered = df[df['delivery_days'].notna() & (df['delivery_days'] > 0)].copy()
delivered['delivery_bucket'] = pd.cut(
    delivered['delivery_days'],
    bins=[0, 7, 14, 21, 28, 100],
    labels=['0-7 days', '8-14 days', '15-21 days', '22-28 days', '28+ days']
)
del_perf = delivered.groupby('delivery_bucket', observed=True).agg(
    Orders=('order_id', 'count'),
    Avg_Review=('review_score', 'mean'),
    Satisfaction_pct=('review_score', lambda x: (x >= 4).mean() * 100),
).reset_index()
print(del_perf.round(1).to_string(index=False))

# ── 7. Payment Analysis ──
print("\n── 7. PAYMENT METHOD BREAKDOWN ──")
pay = df.groupby('payment_type').agg(
    Transactions=('order_id', 'count'),
    Total_Value=('payment_value', 'sum'),
    Avg_Value=('payment_value', 'mean'),
    Avg_Installments=('payment_installments', 'mean'),
).sort_values('Total_Value', ascending=False).reset_index()
pay['%_of_Revenue'] = (pay['Total_Value'] / pay['Total_Value'].sum() * 100).round(1)
print(pay.round(2).to_string(index=False))

# ── 8. Late Delivery by State ──
print("\n── 8. LATE DELIVERY BY STATE (Top 10 worst) ──")
late_by_state = delivered.groupby('customer_state').agg(
    Avg_Days=('delivery_days', 'mean'),
    Late_pct=('is_late_delivery', lambda x: x.mean() * 100),
    Orders=('order_id', 'nunique'),
    Avg_Review=('review_score', 'mean'),
).sort_values('Late_pct', ascending=False).head(10).reset_index()
print(late_by_state.round(1).to_string(index=False))

print("\n" + "=" * 70)
print("✅ Analysis complete! Use these results for the Power BI dashboard.")
print("=" * 70)
