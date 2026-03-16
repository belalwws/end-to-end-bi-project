"""
Generate Retail E-Commerce Dataset (Multiple Tables)
======================================================
Creates a realistic multi-table e-commerce dataset for the
End-to-End BI project: orders, items, customers, products, payments, reviews.
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import os

np.random.seed(42)
BASE_DIR = os.path.dirname(os.path.dirname(__file__))
OUTPUT_DIR = os.path.join(BASE_DIR, 'data', 'raw')
os.makedirs(OUTPUT_DIR, exist_ok=True)

# ─── CONFIG ───
NUM_CUSTOMERS = 4500
NUM_PRODUCTS = 350
NUM_SELLERS = 120
NUM_ORDERS = 12000
START_DATE = datetime(2022, 1, 1)
END_DATE = datetime(2024, 12, 31)

STATES = ['SP', 'RJ', 'MG', 'RS', 'PR', 'BA', 'SC', 'CE', 'GO', 'PE',
          'DF', 'ES', 'PA', 'MA', 'MT', 'MS', 'PB', 'RN', 'AL', 'PI']
STATE_WEIGHTS = [0.30, 0.12, 0.10, 0.06, 0.05, 0.05, 0.04, 0.04, 0.03, 0.03,
                 0.03, 0.02, 0.02, 0.02, 0.02, 0.01, 0.01, 0.01, 0.01, 0.03]

CITIES = {
    'SP': ['Sao Paulo', 'Campinas', 'Santos', 'Guarulhos', 'Sorocaba'],
    'RJ': ['Rio de Janeiro', 'Niteroi', 'Petropolis'],
    'MG': ['Belo Horizonte', 'Uberlandia', 'Juiz de Fora'],
    'RS': ['Porto Alegre', 'Caxias do Sul', 'Pelotas'],
    'PR': ['Curitiba', 'Londrina', 'Maringa'],
    'BA': ['Salvador', 'Feira de Santana'],
    'SC': ['Florianopolis', 'Joinville', 'Blumenau'],
    'CE': ['Fortaleza', 'Juazeiro do Norte'],
    'GO': ['Goiania', 'Anapolis'],
    'PE': ['Recife', 'Olinda'],
}

CATEGORIES = [
    'Electronics', 'Computers', 'Home Appliances', 'Furniture', 'Beauty & Health',
    'Sports & Leisure', 'Books', 'Toys', 'Fashion', 'Office Supplies',
    'Garden & Tools', 'Baby Products', 'Food & Beverages', 'Pet Shop',
    'Automotive', 'Music & Instruments', 'Arts & Crafts'
]
CATEGORY_PRICE_RANGE = {
    'Electronics': (50, 800), 'Computers': (200, 2500), 'Home Appliances': (30, 600),
    'Furniture': (80, 1500), 'Beauty & Health': (10, 150), 'Sports & Leisure': (20, 400),
    'Books': (8, 60), 'Toys': (15, 200), 'Fashion': (20, 300), 'Office Supplies': (5, 100),
    'Garden & Tools': (15, 350), 'Baby Products': (10, 250), 'Food & Beverages': (5, 80),
    'Pet Shop': (8, 120), 'Automotive': (20, 500), 'Music & Instruments': (30, 800),
    'Arts & Crafts': (5, 100),
}

PAYMENT_TYPES = ['credit_card', 'boleto', 'debit_card', 'voucher']
PAYMENT_WEIGHTS = [0.55, 0.25, 0.12, 0.08]

ORDER_STATUSES = ['delivered', 'shipped', 'canceled', 'processing', 'unavailable']
STATUS_WEIGHTS = [0.85, 0.05, 0.04, 0.04, 0.02]


def _generate_comment(score):
    """Generate a simple review comment based on score."""
    if score >= 4:
        comments = ['Great product!', 'Fast delivery', 'Very satisfied', 'Excellent quality',
                     'Recommended!', 'Perfect', 'Love it', 'As described', '', '', '']
    elif score == 3:
        comments = ['OK product', 'Average quality', 'Decent', 'Could be better', '', '', '']
    else:
        comments = ['Bad quality', 'Late delivery', 'Not as described', 'Disappointed',
                     'Would not recommend', 'Terrible', 'Broken on arrival', '', '', '']
    return np.random.choice(comments)

FIRST_NAMES = ['Lucas', 'Ana', 'Pedro', 'Maria', 'Rafael', 'Julia', 'Matheus', 'Beatriz',
               'Gabriel', 'Laura', 'Carlos', 'Fernanda', 'Bruno', 'Camila', 'Diego', 'Leticia',
               'Felipe', 'Amanda', 'Thiago', 'Isabela', 'Gustavo', 'Patricia', 'Leonardo', 'Daniela']
LAST_NAMES = ['Silva', 'Santos', 'Oliveira', 'Souza', 'Rodrigues', 'Ferreira', 'Almeida',
              'Pereira', 'Lima', 'Gomes', 'Costa', 'Ribeiro', 'Martins', 'Carvalho', 'Araujo',
              'Melo', 'Barbosa', 'Nascimento', 'Moura', 'Dias']


# ═══════════════════════════════════════════
# 1. CUSTOMERS TABLE
# ═══════════════════════════════════════════
print("Generating customers...")
customers = []
for i in range(NUM_CUSTOMERS):
    state = np.random.choice(STATES, p=STATE_WEIGHTS)
    city_list = CITIES.get(state, [state + ' City'])
    customers.append({
        'customer_id': f"CUST-{i+1:05d}",
        'customer_name': f"{np.random.choice(FIRST_NAMES)} {np.random.choice(LAST_NAMES)}",
        'customer_city': np.random.choice(city_list),
        'customer_state': state,
        'customer_zip_code': f"{np.random.randint(10000, 99999)}",
    })
customers_df = pd.DataFrame(customers)

# ═══════════════════════════════════════════
# 2. PRODUCTS TABLE
# ═══════════════════════════════════════════
print("Generating products...")
products = []
for i in range(NUM_PRODUCTS):
    cat = np.random.choice(CATEGORIES)
    weight = round(np.random.uniform(0.1, 30), 1)
    products.append({
        'product_id': f"PROD-{i+1:04d}",
        'product_category': cat,
        'product_name': f"{cat} Item {i+1}",
        'product_weight_g': int(weight * 1000),
        'product_length_cm': np.random.randint(5, 100),
        'product_height_cm': np.random.randint(2, 60),
        'product_width_cm': np.random.randint(5, 80),
    })
products_df = pd.DataFrame(products)

# ═══════════════════════════════════════════
# 3. SELLERS TABLE
# ═══════════════════════════════════════════
print("Generating sellers...")
sellers = []
for i in range(NUM_SELLERS):
    state = np.random.choice(STATES[:10])
    city_list = CITIES.get(state, [state + ' City'])
    sellers.append({
        'seller_id': f"SELL-{i+1:04d}",
        'seller_city': np.random.choice(city_list),
        'seller_state': state,
    })
sellers_df = pd.DataFrame(sellers)

# ═══════════════════════════════════════════
# 4. ORDERS + ORDER ITEMS + PAYMENTS + REVIEWS
# ═══════════════════════════════════════════
print("Generating orders, items, payments, reviews...")
orders = []
order_items = []
payments = []
reviews = []

for i in range(NUM_ORDERS):
    order_id = f"ORD-{i+1:06d}"
    customer = np.random.choice(customers_df['customer_id'].values)
    
    # Date with seasonality (Black Friday / Christmas boost)
    order_date = START_DATE + timedelta(days=np.random.randint(0, (END_DATE - START_DATE).days))
    
    status = np.random.choice(ORDER_STATUSES, p=STATUS_WEIGHTS)
    
    # Delivery dates
    if status == 'delivered':
        delivery_days = np.random.randint(2, 35)
        delivered_date = order_date + timedelta(days=delivery_days)
        estimated_delivery = order_date + timedelta(days=np.random.randint(7, 30))
    else:
        delivered_date = None
        estimated_delivery = order_date + timedelta(days=np.random.randint(7, 30))
    
    orders.append({
        'order_id': order_id,
        'customer_id': customer,
        'order_status': status,
        'order_purchase_timestamp': order_date.strftime('%Y-%m-%d %H:%M:%S'),
        'order_delivered_timestamp': delivered_date.strftime('%Y-%m-%d %H:%M:%S') if delivered_date else None,
        'order_estimated_delivery_date': estimated_delivery.strftime('%Y-%m-%d'),
    })
    
    # Order items (1-3 items per order)
    num_items = np.random.choice([1, 2, 3], p=[0.70, 0.22, 0.08])
    order_total = 0
    
    for j in range(num_items):
        product = products_df.sample(1).iloc[0]
        seller = np.random.choice(sellers_df['seller_id'].values)
        price_range = CATEGORY_PRICE_RANGE.get(product['product_category'], (10, 200))
        price = round(np.random.uniform(*price_range), 2)
        freight = round(np.random.uniform(5, 50), 2)
        order_total += price + freight
        
        order_items.append({
            'order_id': order_id,
            'order_item_id': j + 1,
            'product_id': product['product_id'],
            'seller_id': seller,
            'price': price,
            'freight_value': freight,
        })
    
    # Payment
    payment_type = np.random.choice(PAYMENT_TYPES, p=PAYMENT_WEIGHTS)
    installments = 1
    if payment_type == 'credit_card':
        installments = np.random.choice([1, 2, 3, 4, 5, 6, 8, 10, 12],
                                         p=[0.25, 0.15, 0.15, 0.10, 0.10, 0.08, 0.07, 0.05, 0.05])
    payments.append({
        'order_id': order_id,
        'payment_type': payment_type,
        'payment_installments': installments,
        'payment_value': round(order_total, 2),
    })
    
    # Review (only for delivered orders, ~80% leave review)
    if status == 'delivered' and np.random.random() < 0.80:
        # Delivery time affects review score
        if delivered_date and estimated_delivery:
            was_late = delivered_date > estimated_delivery
            if was_late:
                score = np.random.choice([1, 2, 3, 4, 5], p=[0.20, 0.25, 0.25, 0.20, 0.10])
            else:
                score = np.random.choice([1, 2, 3, 4, 5], p=[0.05, 0.08, 0.12, 0.30, 0.45])
        else:
            score = np.random.choice([1, 2, 3, 4, 5], p=[0.08, 0.10, 0.15, 0.30, 0.37])
        
        reviews.append({
            'order_id': order_id,
            'review_score': score,
            'review_comment': _generate_comment(score),
            'review_creation_date': (order_date + timedelta(days=np.random.randint(1, 30))).strftime('%Y-%m-%d'),
        })

def _generate_comment_unused(score):
    """Duplicate — already defined above."""
    pass


# Re-generate reviews with proper function
reviews = []
for i in range(NUM_ORDERS):
    order_id = f"ORD-{i+1:06d}"
    order_row = orders[i]
    if order_row['order_status'] == 'delivered' and np.random.random() < 0.80:
        delivered = order_row['order_delivered_timestamp']
        estimated = order_row['order_estimated_delivery_date']
        if delivered and estimated:
            was_late = delivered > estimated
            if was_late:
                score = np.random.choice([1, 2, 3, 4, 5], p=[0.20, 0.25, 0.25, 0.20, 0.10])
            else:
                score = np.random.choice([1, 2, 3, 4, 5], p=[0.05, 0.08, 0.12, 0.30, 0.45])
        else:
            score = np.random.choice([1, 2, 3, 4, 5], p=[0.08, 0.10, 0.15, 0.30, 0.37])
        
        reviews.append({
            'order_id': order_id,
            'review_score': score,
            'review_comment': _generate_comment(score),
            'review_creation_date': (
                datetime.strptime(order_row['order_purchase_timestamp'], '%Y-%m-%d %H:%M:%S') +
                timedelta(days=np.random.randint(1, 30))
            ).strftime('%Y-%m-%d'),
        })

# ═══════════════════════════════════════════
# SAVE ALL TABLES
# ═══════════════════════════════════════════
orders_df = pd.DataFrame(orders)
order_items_df = pd.DataFrame(order_items)
payments_df = pd.DataFrame(payments)
reviews_df = pd.DataFrame(reviews)

tables = {
    'customers': customers_df,
    'products': products_df,
    'sellers': sellers_df,
    'orders': orders_df,
    'order_items': order_items_df,
    'payments': payments_df,
    'reviews': reviews_df,
}

for name, df in tables.items():
    path = os.path.join(OUTPUT_DIR, f'{name}.csv')
    df.to_csv(path, index=False)
    print(f"  ✅ {name}.csv — {len(df):,} rows × {len(df.columns)} cols")

print(f"\n🎉 All tables generated in {OUTPUT_DIR}")
print(f"   Total: {sum(len(df) for df in tables.values()):,} rows across {len(tables)} tables")
