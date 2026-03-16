# End-to-End Retail E-Commerce BI Project

## Overview
Complete Business Intelligence project — from **raw data** through **cleaning**, **SQL analysis**, and **Power BI dashboard** to **actionable business insights**. Analyzes Brazilian e-commerce data across 7 related tables.

## Architecture
```
Raw CSVs (7 tables) → Python Cleaning → SQL Analysis → Power BI Dashboard → Insights Report
```

## Key Results
- Analyzed **12,000+ orders** from **4,500 customers** across **17 product categories**
- Identified **90%+ one-time buyer rate** — critical retention opportunity
- Found **strong correlation** between delivery time and customer satisfaction
- Provided **6 actionable recommendations** with expected impact estimates

## Project Structure
```
project-3-end-to-end-bi/
├── data/
│   ├── raw/                        # 7 source CSV tables
│   │   ├── orders.csv
│   │   ├── order_items.csv
│   │   ├── customers.csv
│   │   ├── products.csv
│   │   ├── sellers.csv
│   │   ├── payments.csv
│   │   └── reviews.csv
│   └── cleaned/                    # Cleaned tables + master
│       ├── orders_clean.csv
│       ├── order_items_clean.csv
│       ├── customers_clean.csv
│       ├── products_clean.csv
│       ├── reviews_clean.csv
│       └── master_table.csv
├── cleaning/
│   ├── generate_dataset.py         # Generate source data
│   └── clean_pipeline.py           # Full cleaning pipeline
├── sql/
│   ├── analysis_queries.sql        # All SQL queries
│   └── run_analysis.py             # Execute analysis (no DB needed)
├── dashboard/                      # Power BI .pbix file goes here
├── docs/
│   ├── insights_report.md          # Business insights
│   ├── data_dictionary.md          # Column definitions
│   └── dax_measures.md             # DAX formulas
├── screenshots/                    # Dashboard screenshots
├── requirements.txt
├── .gitignore
└── README.md
```

## How to Reproduce

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Generate the dataset (7 tables)
python cleaning/generate_dataset.py

# 3. Run cleaning pipeline → creates master_table.csv
python cleaning/clean_pipeline.py

# 4. Run SQL-style analysis
python sql/run_analysis.py

# 5. Open Power BI → import data/cleaned/master_table.csv
#    Build dashboard using docs/dax_measures.md
```

## Tools & Technologies

| Layer | Tool |
|-------|------|
| Data Generation | Python (pandas, numpy) |
| Data Cleaning | Python (pandas) |
| Data Analysis | SQL + Python |
| Visualization | Power BI Desktop |
| Measures | DAX |
| Version Control | Git / GitHub |

## Dashboard Pages

| # | Page | Focus |
|---|------|-------|
| 1 | Executive Overview | KPIs, revenue trend, geographic distribution |
| 2 | Customer Intelligence | Segmentation, CLV, retention metrics |
| 3 | Product Deep-Dive | Category performance, review analysis |
| 4 | Operations & Delivery | Delivery times, late %, satisfaction correlation |
| 5 | Growth & Trends | YoY growth, seasonality, forecasting |

## Key Insights
1. **São Paulo drives ~30% of revenue** — but Northern states are growing fastest
2. **90%+ one-time buyers** — loyalty program could increase retention by 15%
3. **Late deliveries reduce satisfaction by 40%** — regional fulfillment needed
4. **Credit card dominates** (55%) — installment incentives can boost conversion
5. **Electronics leads revenue** but Beauty & Health has highest customer satisfaction

## Documentation
- [Data Dictionary](docs/data_dictionary.md) — All column definitions
- [Insights Report](docs/insights_report.md) — Business findings & recommendations
- [DAX Measures](docs/dax_measures.md) — Power BI calculated measures

---
*Flagship BI portfolio project demonstrating end-to-end data pipeline, analysis, and business storytelling.*
