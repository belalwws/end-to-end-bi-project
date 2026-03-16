# DAX Measures — Retail E-Commerce Dashboard

## Core KPIs

```dax
Total Revenue = SUM(master[price])

Total Freight = SUM(master[freight_value])

Total GMV = [Total Revenue] + [Total Freight]

Total Orders = DISTINCTCOUNT(master[order_id])

Total Customers = DISTINCTCOUNT(master[customer_id])

Avg Order Value = DIVIDE([Total Revenue], [Total Orders], 0)

Avg Review Score = AVERAGE(master[review_score])
```

## Growth Measures

```dax
YoY Revenue Growth = 
VAR CurrentYear = [Total Revenue]
VAR PrevYear = CALCULATE([Total Revenue], SAMEPERIODLASTYEAR('Date'[Date]))
RETURN DIVIDE(CurrentYear - PrevYear, PrevYear, 0)

MoM Revenue Growth = 
VAR CurrentMonth = [Total Revenue]
VAR PrevMonth = CALCULATE([Total Revenue], DATEADD('Date'[Date], -1, MONTH))
RETURN DIVIDE(CurrentMonth - PrevMonth, PrevMonth, 0)
```

## Customer Metrics

```dax
Repeat Customer Rate = 
VAR RepeatCustomers = COUNTROWS(
    FILTER(
        SUMMARIZE(master, master[customer_id], "OC", DISTINCTCOUNT(master[order_id])),
        [OC] > 1
    )
)
RETURN DIVIDE(RepeatCustomers, [Total Customers], 0)

New Customers = 
CALCULATE(
    DISTINCTCOUNT(master[customer_id]),
    FILTER(
        master,
        master[order_purchase_timestamp] = 
        CALCULATE(MIN(master[order_purchase_timestamp]), ALLEXCEPT(master, master[customer_id]))
    )
)
```

## Delivery Metrics

```dax
Avg Delivery Days = AVERAGE(master[delivery_days])

Late Delivery % = 
DIVIDE(
    CALCULATE(COUNTROWS(master), master[is_late_delivery] = 1),
    CALCULATE(COUNTROWS(master), master[is_late_delivery] IN {0, 1}),
    0
)

Customer Satisfaction % = 
DIVIDE(
    CALCULATE(COUNTROWS(master), master[review_score] >= 4),
    CALCULATE(COUNTROWS(master), NOT ISBLANK(master[review_score])),
    0
)
```

## Conditional Formatting

```dax
Review Color = 
SWITCH(
    TRUE(),
    [Avg Review Score] >= 4, "#2ECC71",
    [Avg Review Score] >= 3, "#F39C12",
    "#E74C3C"
)

Growth Arrow = IF([YoY Revenue Growth] >= 0, "▲", "▼")
```
