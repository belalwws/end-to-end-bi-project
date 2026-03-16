"""
End-to-End Data Cleaning Pipeline — Retail E-Commerce
=======================================================
Cleans all raw tables and produces a master analysis table.
"""

import pandas as pd
import numpy as np
import os
import warnings
warnings.filterwarnings('ignore')

BASE_DIR = os.path.dirname(os.path.dirname(__file__))
RAW_DIR = os.path.join(BASE_DIR, 'data', 'raw')
CLEAN_DIR = os.path.join(BASE_DIR, 'data', 'cleaned')
os.makedirs(CLEAN_DIR, exist_ok=True)


def load_all_tables():
    """Load all raw CSV tables."""
    tables = {}
    for name in ['orders', 'order_items', 'customers', 'products', 'sellers', 'payments', 'reviews']:
        path = os.path.join(RAW_DIR, f'{name}.csv')
        tables[name] = pd.read_csv(path)
        print(f"  📦 {name}: {tables[name].shape[0]:,} rows × {tables[name].shape[1]} cols | Nulls: {tables[name].isnull().sum().sum()}")
    return tables


def clean_orders(df):
    """Clean orders table."""
    print("\n🧹 Cleaning: orders")
    
    # Parse dates
    df['order_purchase_timestamp'] = pd.to_datetime(df['order_purchase_timestamp'], errors='coerce')
    df['order_delivered_timestamp'] = pd.to_datetime(df['order_delivered_timestamp'], errors='coerce')
    df['order_estimated_delivery_date'] = pd.to_datetime(df['order_estimated_delivery_date'], errors='coerce')
    
    # Drop orders with no purchase date
    before = len(df)
    df = df.dropna(subset=['order_purchase_timestamp'])
    print(f"  Dropped {before - len(df)} rows with no purchase date")
    
    # Add time dimensions
    df['order_year'] = df['order_purchase_timestamp'].dt.year
    df['order_month'] = df['order_purchase_timestamp'].dt.month
    df['order_quarter'] = df['order_purchase_timestamp'].dt.quarter
    df['order_day_of_week'] = df['order_purchase_timestamp'].dt.day_name()
    
    # Delivery metrics
    df['delivery_days'] = (df['order_delivered_timestamp'] - df['order_purchase_timestamp']).dt.days
    df.loc[df['delivery_days'] < 0, 'delivery_days'] = np.nan
    
    df['is_late_delivery'] = (
        df['order_delivered_timestamp'] > df['order_estimated_delivery_date']
    ).astype(float)
    df.loc[df['order_delivered_timestamp'].isna(), 'is_late_delivery'] = np.nan
    
    # Clean status
    df['order_status'] = df['order_status'].str.strip().str.lower()
    
    print(f"  ✅ {len(df):,} rows | Added delivery_days, is_late_delivery, time dims")
    return df


def clean_order_items(df):
    """Clean order items."""
    print("\n🧹 Cleaning: order_items")
    
    df['price'] = pd.to_numeric(df['price'], errors='coerce')
    df['freight_value'] = pd.to_numeric(df['freight_value'], errors='coerce')
    
    before = len(df)
    df = df[df['price'] > 0]
    print(f"  Removed {before - len(df)} rows with price <= 0")
    
    df['total_value'] = df['price'] + df['freight_value'].fillna(0)
    df = df.drop_duplicates()
    
    print(f"  ✅ {len(df):,} rows | Added total_value")
    return df


def clean_customers(df):
    """Clean customers."""
    print("\n🧹 Cleaning: customers")
    
    df['customer_city'] = df['customer_city'].str.strip().str.title()
    df['customer_state'] = df['customer_state'].str.strip().str.upper()
    df = df.drop_duplicates(subset=['customer_id'], keep='first')
    
    print(f"  ✅ {len(df):,} rows | {df['customer_state'].nunique()} states")
    return df


def clean_products(df):
    """Clean products."""
    print("\n🧹 Cleaning: products")
    
    df['product_category'] = df['product_category'].str.strip().str.title()
    df['product_category'] = df['product_category'].fillna('Unknown')
    
    for col in ['product_weight_g', 'product_length_cm', 'product_height_cm', 'product_width_cm']:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors='coerce')
            df[col] = df[col].fillna(df[col].median())
    
    df = df.drop_duplicates(subset=['product_id'], keep='first')
    print(f"  ✅ {len(df):,} rows | {df['product_category'].nunique()} categories")
    return df


def clean_reviews(df):
    """Clean reviews."""
    print("\n🧹 Cleaning: reviews")
    
    df['review_score'] = pd.to_numeric(df['review_score'], errors='coerce')
    df = df[df['review_score'].between(1, 5)]
    
    df['sentiment'] = pd.cut(
        df['review_score'],
        bins=[0, 2, 3, 5],
        labels=['Negative', 'Neutral', 'Positive']
    )
    
    df = df.drop_duplicates(subset=['order_id'], keep='first')
    print(f"  ✅ {len(df):,} rows")
    return df


def create_master_table(tables):
    """Join all tables into master analysis table."""
    print("\n🔗 Creating Master Table...")
    
    orders = tables['orders']
    order_items = tables['order_items']
    customers = tables['customers']
    products = tables['products']
    payments = tables['payments']
    reviews = tables['reviews']
    
    # Start with orders + items
    master = orders.merge(order_items, on='order_id', how='inner')
    print(f"  orders + items: {len(master):,} rows")
    
    # Add customer info
    master = master.merge(customers, on='customer_id', how='left')
    print(f"  + customers: {len(master):,} rows")
    
    # Add product info
    master = master.merge(products, on='product_id', how='left')
    print(f"  + products: {len(master):,} rows")
    
    # Aggregate payments per order
    payment_agg = payments.groupby('order_id').agg({
        'payment_value': 'sum',
        'payment_type': 'first',
        'payment_installments': 'max',
    }).reset_index()
    master = master.merge(payment_agg, on='order_id', how='left')
    print(f"  + payments: {len(master):,} rows")
    
    # Add reviews
    review_cols = reviews[['order_id', 'review_score', 'sentiment']].copy()
    master = master.merge(review_cols, on='order_id', how='left')
    print(f"  + reviews: {len(master):,} rows")
    
    # Revenue tier
    master['revenue_tier'] = pd.cut(
        master['price'],
        bins=[0, 50, 200, 500, float('inf')],
        labels=['Low', 'Medium', 'High', 'Premium']
    )
    
    print(f"\n  ✅ Master table: {master.shape[0]:,} rows × {master.shape[1]} columns")
    return master


def save_all(tables, master):
    """Save all cleaned tables."""
    for name, df in tables.items():
        path = os.path.join(CLEAN_DIR, f'{name}_clean.csv')
        df.to_csv(path, index=False)
    
    master.to_csv(os.path.join(CLEAN_DIR, 'master_table.csv'), index=False)
    print(f"\n💾 All cleaned tables saved to {CLEAN_DIR}")


def print_summary(master):
    """Print final summary statistics."""
    print("\n" + "=" * 65)
    print("📊 MASTER TABLE SUMMARY")
    print("=" * 65)
    print(f"Total Records:      {len(master):,}")
    print(f"Total Revenue:      R$ {master['price'].sum():,.2f}")
    print(f"Total Freight:      R$ {master['freight_value'].sum():,.2f}")
    print(f"Total GMV:          R$ {master['total_value'].sum():,.2f}")
    print(f"Unique Orders:      {master['order_id'].nunique():,}")
    print(f"Unique Customers:   {master['customer_id'].nunique():,}")
    print(f"Unique Products:    {master['product_id'].nunique():,}")
    print(f"Avg Order Value:    R$ {master.groupby('order_id')['price'].sum().mean():,.2f}")
    print(f"Avg Review Score:   {master['review_score'].mean():.2f}")
    print(f"Late Delivery %:    {master['is_late_delivery'].mean()*100:.1f}%")
    print()
    
    print("Revenue by State (Top 10):")
    top_states = master.groupby('customer_state')['price'].sum().sort_values(ascending=False).head(10)
    for state, rev in top_states.items():
        print(f"  {state}: R$ {rev:>12,.2f}")
    
    print()
    print("Revenue by Category (Top 10):")
    top_cats = master.groupby('product_category')['price'].sum().sort_values(ascending=False).head(10)
    for cat, rev in top_cats.items():
        print(f"  {cat:25s}: R$ {rev:>12,.2f}")


def main():
    print("🚀 RETAIL E-COMMERCE CLEANING PIPELINE")
    print("=" * 65)
    
    # Load
    print("\n📥 Loading raw tables...")
    tables = load_all_tables()
    
    # Clean each table
    tables['orders'] = clean_orders(tables['orders'])
    tables['order_items'] = clean_order_items(tables['order_items'])
    tables['customers'] = clean_customers(tables['customers'])
    tables['products'] = clean_products(tables['products'])
    tables['reviews'] = clean_reviews(tables['reviews'])
    
    # Create master
    master = create_master_table(tables)
    
    # Save
    save_all(tables, master)
    
    # Summary
    print_summary(master)
    
    print("\n🎉 PIPELINE COMPLETE!")
    return master


if __name__ == '__main__':
    master = main()
