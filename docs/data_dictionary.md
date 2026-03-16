# Data Dictionary — Retail E-Commerce

## Source Tables

### orders
| Column | Type | Description |
|--------|------|-------------|
| order_id | string | Unique order identifier |
| customer_id | string | Customer who placed the order |
| order_status | string | delivered / shipped / canceled / processing |
| order_purchase_timestamp | datetime | When the order was placed |
| order_delivered_timestamp | datetime | When the order was delivered (null if not delivered) |
| order_estimated_delivery_date | date | Estimated delivery date |

### order_items
| Column | Type | Description |
|--------|------|-------------|
| order_id | string | Links to orders table |
| order_item_id | int | Item sequence within the order |
| product_id | string | Links to products table |
| seller_id | string | Links to sellers table |
| price | float | Item price in R$ (BRL) |
| freight_value | float | Shipping cost in R$ |

### customers
| Column | Type | Description |
|--------|------|-------------|
| customer_id | string | Unique customer identifier |
| customer_name | string | Customer full name |
| customer_city | string | City |
| customer_state | string | State (2-letter code) |
| customer_zip_code | string | ZIP code |

### products
| Column | Type | Description |
|--------|------|-------------|
| product_id | string | Unique product identifier |
| product_category | string | Product category name |
| product_name | string | Product description |
| product_weight_g | int | Weight in grams |
| product_length_cm | int | Length in cm |
| product_height_cm | int | Height in cm |
| product_width_cm | int | Width in cm |

### sellers
| Column | Type | Description |
|--------|------|-------------|
| seller_id | string | Unique seller identifier |
| seller_city | string | Seller city |
| seller_state | string | Seller state (2-letter code) |

### payments
| Column | Type | Description |
|--------|------|-------------|
| order_id | string | Links to orders table |
| payment_type | string | credit_card / boleto / debit_card / voucher |
| payment_installments | int | Number of installments |
| payment_value | float | Total payment amount in R$ |

### reviews
| Column | Type | Description |
|--------|------|-------------|
| order_id | string | Links to orders table |
| review_score | int | Customer rating (1-5) |
| review_comment | string | Optional text comment |
| review_creation_date | date | When the review was posted |

## Calculated Columns (Master Table)

| Column | Type | Source | Description |
|--------|------|--------|-------------|
| order_year | int | Calculated | Year extracted from purchase date |
| order_month | int | Calculated | Month (1-12) |
| order_quarter | int | Calculated | Quarter (1-4) |
| order_day_of_week | string | Calculated | Day name (Monday, etc.) |
| delivery_days | float | Calculated | Days between purchase and delivery |
| is_late_delivery | float | Calculated | 1 if delivered after estimated date |
| total_value | float | Calculated | price + freight_value |
| sentiment | string | Calculated | Negative (1-2) / Neutral (3) / Positive (4-5) |
| revenue_tier | string | Calculated | Low / Medium / High / Premium |
