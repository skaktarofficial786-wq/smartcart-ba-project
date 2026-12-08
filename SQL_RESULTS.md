# SQL results

Output of every labelled query in `smartcart_queries.sql` on the synthetic dataset (first 15 rows shown).

## Q01: Total orders

|   total_orders |
|---------------:|
|          30000 |

## Q02: Total revenue (gross order value, all statuses) and net delivered revenue

|   gross_order_value |   delivered_value |   avg_order_value |
|--------------------:|------------------:|------------------:|
|         4.18677e+07 |        3.3427e+07 |              1396 |

## Q03: Top 10 selling products by units (cancelled orders excluded)

| sku     | product_name                            | category                |   units_sold |          revenue |
|:--------|:----------------------------------------|:------------------------|-------------:|-----------------:|
| EL-0080 | Fast-Charge Power Bank 10000mAh (Black) | Electronics Accessories |         4547 |      2.81459e+06 |
| HM-0040 | Boho LED String Lights (Black)          | Home Products           |         2480 |      1.80792e+06 |
| JW-0005 | Oxidised Silver Anklet (Gold)           | Jewellery               |         2062 | 843358           |
| EL-0007 | Slim Bluetooth Speaker (Black)          | Electronics Accessories |         1429 | 641621           |
| JW-0106 | Meenakari Bracelet (Red)                | Jewellery               |         1323 | 977697           |
| CL-0107 | Cotton T-Shirt (Blue)                   | Clothing                |         1256 | 852824           |
| EL-0061 | Shockproof Wireless Earbuds (Blue)      | Electronics Accessories |          925 | 239575           |
| JW-0003 | Rose Gold Bracelet (Pink)               | Jewellery               |          872 | 391528           |
| HM-0044 | Scented Candle Set (Blue)               | Home Products           |          785 |      1.05896e+06 |
| CL-0008 | Linen Palazzo (Gold)                    | Clothing                |          776 | 620024           |

## Q04: Daily sales trend (use strftime('%Y-%m', order_date) for monthly; MySQL: DATE_FORMAT, SQL Server: FORMAT)

| order_day   |   orders |      order_value |
|:------------|---------:|-----------------:|
| 2026-11-01  |      942 |      1.37727e+06 |
| 2026-11-02  |      871 |      1.22053e+06 |
| 2026-11-03  |      915 |      1.24811e+06 |
| 2026-11-04  |     1188 |      1.72028e+06 |
| 2026-11-05  |     1271 |      1.69441e+06 |
| 2026-11-06  |     1312 |      1.88064e+06 |
| 2026-11-07  |     1559 |      2.22487e+06 |
| 2026-11-08  |     1722 |      2.49036e+06 |
| 2026-11-09  |      693 | 985988           |
| 2026-11-10  |      692 | 972456           |
| 2026-11-11  |      887 |      1.21961e+06 |
| 2026-11-12  |      899 |      1.2137e+06  |
| 2026-11-13  |      845 |      1.15777e+06 |
| 2026-11-14  |     1023 |      1.39696e+06 |
| 2026-11-15  |      973 |      1.38232e+06 |

## Q05: Weekly revenue by category

|   week_no | category                |          revenue |
|----------:|:------------------------|-----------------:|
|        43 | Clothing                | 493903           |
|        43 | Electronics Accessories | 258321           |
|        43 | Home Products           | 269366           |
|        43 | Jewellery               | 237467           |
|        44 | Clothing                |      4.24209e+06 |
|        44 | Electronics Accessories |      2.37332e+06 |
|        44 | Home Products           |      2.60148e+06 |
|        44 | Jewellery               |      2.20688e+06 |
|        45 | Clothing                |      2.82428e+06 |
|        45 | Electronics Accessories |      1.66776e+06 |
|        45 | Home Products           |      1.73995e+06 |
|        45 | Jewellery               |      1.50074e+06 |
|        46 | Clothing                |      3.0599e+06  |
|        46 | Electronics Accessories |      1.66467e+06 |
|        46 | Home Products           |      1.80087e+06 |

## Q06: Cancelled orders by reason

| cancel_reason          |   cancelled_orders |   pct_of_cancellations |
|:-----------------------|-------------------:|-----------------------:|
| Payment Failure        |                631 |                   27.2 |
| Customer Changed Mind  |                546 |                   23.5 |
| Out of Stock           |                469 |                   20.2 |
| Delayed Dispatch       |                410 |                   17.7 |
| Long Delivery Estimate |                266 |                   11.5 |

## Q07: Customers with multiple orders (registered customers only)

|   customer_id | customer_name   | city        |   orders |   lifetime_value |
|--------------:|:----------------|:------------|---------:|-----------------:|
|         26625 | Amit Banerjee   | Mumbai      |        7 |            17449 |
|         17348 | Imran Roy       | Siliguri    |        7 |            13927 |
|          2653 | Suman Banerjee  | Kochi       |        7 |            12718 |
|         17226 | Sneha Banerjee  | Chennai     |        7 |             6790 |
|          8143 | Imran Reddy     | Mumbai      |        7 |             5752 |
|           235 | Ayesha Patel    | Bhubaneswar |        6 |            14212 |
|         25068 | Sourav Banerjee | Delhi       |        6 |            13230 |
|         15714 | Tanya Khan      | Lucknow     |        6 |            10891 |
|         22237 | Kavya Patel     | Bengaluru   |        6 |             9886 |
|          5574 | Suman Mukherjee | Patna       |        6 |             9098 |
|          7376 | Priya Ali       | Nashik      |        6 |             8976 |
|         27123 | Arjun Banerjee  | Hyderabad   |        6 |             8927 |
|         28284 | Amit Sharma     | Guwahati    |        6 |             8887 |
|         20388 | Debashis Singh  | Mumbai      |        6 |             8818 |
|          2935 | Neha Banerjee   | Mumbai      |        6 |             8518 |

## Q08: Repeat-customer share

|   repeat_customers |   customers_with_orders |   repeat_pct |
|-------------------:|------------------------:|-------------:|
|               5414 |                   14898 |         36.3 |

## Q09: Low-stock and out-of-stock products

| sku     | product_name                          | category                |   available_stock |   reserved_stock |   reorder_level | stock_flag   |
|:--------|:--------------------------------------|:------------------------|------------------:|-----------------:|----------------:|:-------------|
| JW-0002 | Pearl Drop Anklet (Black)             | Jewellery               |                 0 |               17 |              57 | Out of stock |
| JW-0056 | Pearl Drop Necklace Set (Grey)        | Jewellery               |                 0 |                8 |              34 | Out of stock |
| CL-0086 | Embroidered Kurti (White)             | Clothing                |                 0 |                5 |              18 | Out of stock |
| EL-0028 | Pro Type-C Cable (Red)                | Electronics Accessories |                 0 |                4 |              16 | Out of stock |
| EL-0078 | Fast-Charge Wireless Earbuds (Grey)   | Electronics Accessories |                 0 |                4 |              15 | Out of stock |
| EL-0038 | Slim Power Bank 10000mAh (Black)      | Electronics Accessories |                 0 |                4 |              14 | Out of stock |
| EL-0068 | Shockproof Phone Case (White)         | Electronics Accessories |                 0 |                1 |              14 | Out of stock |
| EL-0088 | Slim Bluetooth Speaker (Black)        | Electronics Accessories |                 0 |                4 |              12 | Out of stock |
| EL-0067 | Fast-Charge Power Bank 10000mAh (Red) | Electronics Accessories |                 0 |                1 |              11 | Out of stock |
| HM-0024 | Boho Storage Basket (Red)             | Home Products           |                 0 |                3 |              11 | Out of stock |
| CL-0067 | Linen Hoodie (Gold)                   | Clothing                |                 0 |                0 |              10 | Out of stock |
| EL-0062 | Pro Power Bank 10000mAh (Blue)        | Electronics Accessories |                 0 |                4 |              10 | Out of stock |
| HM-0007 | Ceramic LED String Lights (Black)     | Home Products           |                 0 |                2 |              10 | Out of stock |
| HM-0012 | Handcrafted LED String Lights (Blue)  | Home Products           |                 0 |                0 |              10 | Out of stock |
| HM-0068 | Scented Cushion Cover (Gold)          | Home Products           |                 0 |                1 |              10 | Out of stock |

## Q10: Stock-health summary

|   out_of_stock_skus |   low_stock_skus |   healthy_skus |   total_skus |
|--------------------:|-----------------:|---------------:|-------------:|
|                  15 |               35 |            350 |          400 |

## Q11: Products with highest return rate (min 150 units sold)

| sku     | product_name                    | category                |   units |   returned_units |   return_rate_pct |
|:--------|:--------------------------------|:------------------------|--------:|-----------------:|------------------:|
| JW-0100 | Kundan Ring (Blue)              | Jewellery               |     158 |               19 |              12   |
| CL-0007 | Printed Hoodie (Pink)           | Clothing                |     185 |               17 |               9.2 |
| CL-0052 | Printed T-Shirt (Gold)          | Clothing                |     157 |               14 |               8.9 |
| CL-0048 | Fleece T-Shirt (Pink)           | Clothing                |     153 |               11 |               7.2 |
| CL-0005 | Embroidered Palazzo (Grey)      | Clothing                |     277 |               19 |               6.9 |
| CL-0057 | Cotton Jacket (Grey)            | Clothing                |     178 |               12 |               6.7 |
| EL-0037 | Shockproof Screen Guard (Green) | Electronics Accessories |     335 |               22 |               6.6 |
| JW-0002 | Pearl Drop Anklet (Black)       | Jewellery               |     215 |               14 |               6.5 |
| CL-0008 | Linen Palazzo (Gold)            | Clothing                |     686 |               40 |               5.8 |
| EL-0069 | Pro Bluetooth Speaker (Blue)    | Electronics Accessories |     158 |                9 |               5.7 |

## K01: Cancellation rate = Cancelled / Total orders

|   cancellation_rate_pct |
|------------------------:|
|                    7.74 |

## K02: RTO rate = RTO / Dispatched ; Delivery success = Delivered / Dispatched

|   dispatched |   rto |   delivered |   rto_rate_pct |   delivery_success_pct |
|-------------:|------:|------------:|---------------:|-----------------------:|
|        27258 |  2238 |       23946 |           8.21 |                  87.85 |

## K03: Return rate = Orders with an accepted return / Delivered orders

|   returned_orders |   delivered_orders |   return_rate_pct |
|------------------:|-------------------:|------------------:|
|              1360 |              23946 |              5.68 |

## K04: On-time dispatch = dispatched by due time / orders due for dispatch (non-cancelled, due before extract date)

|   orders_due |   on_time |   on_time_dispatch_pct |
|-------------:|----------:|-----------------------:|
|        27678 |     20173 |                  72.88 |

## K05: Inventory accuracy = SKUs where system count = physical count / SKUs audited

|   skus_audited |   matched |   inventory_accuracy_pct |
|---------------:|----------:|-------------------------:|
|            400 |       373 |                    93.25 |

## K06: Average refund processing time (days, paid refunds) by type

| refund_type   |   paid_refunds |   avg_days |
|:--------------|---------------:|-----------:|
| Cancellation  |           1057 |        5.3 |
| RTO           |            326 |        7.9 |
| Return        |            616 |        9.9 |
| ALL           |           1999 |        7.1 |

## K07: Pending refunds (count and value)

| refund_status   |   refunds |   value |
|:----------------|----------:|--------:|
| Approved        |       357 |  332607 |
| Pending         |       508 |  597182 |

## R01: RTO rate by payment mode (COD vs prepaid)

| payment_type   |   dispatched |   rto |   rto_rate_pct |
|:---------------|-------------:|------:|---------------:|
| COD            |         8795 |  1719 |           19.5 |
| Prepaid        |        18463 |   519 |            2.8 |

## R02: RTO rate by city tier

|   city_tier |   dispatched |   rto_rate_pct |
|------------:|-------------:|---------------:|
|           1 |        11982 |            6.7 |
|           2 |         8656 |            8.4 |
|           3 |         6620 |           10.8 |

## R03: RTO rate and on-time dispatch by courier

| courier_name      |   dispatched |   rto_rate_pct |
|:------------------|-------------:|---------------:|
| BlueRoute         |         6857 |           10.2 |
| RapidLine         |         4917 |            8.8 |
| QuickKart Express |         5925 |            7.4 |
| SwiftShip         |         9559 |            7   |

## R04: On-time dispatch by warehouse

| warehouse_name   |   orders_due |   on_time_pct |   avg_delay_hours |
|:-----------------|-------------:|--------------:|------------------:|
| Bengaluru Hub    |        12173 |          68.7 |              15.4 |
| Gurugram Hub     |         7684 |          72.1 |              14.2 |
| Kolkata Hub      |         7821 |          80.1 |              11.8 |

## R05: Cancellation rate: orders with late dispatch vs on-time (is delay linked to cancellation?)

| festive_window       |   orders |   cancel_rate_pct |
|:---------------------|---------:|------------------:|
| Other days           |    22948 |              7.66 |
| Pre-Diwali (4-8 Nov) |     7052 |              8.01 |

## R06: Return reasons by category

| category                | return_reason       |   returns |
|:------------------------|:--------------------|----------:|
| Clothing                | Size/Fit Issue      |       168 |
| Clothing                | Not as Described    |       100 |
| Clothing                | Quality Issue       |        68 |
| Clothing                | Changed Mind        |        61 |
| Clothing                | Wrong Item Received |        51 |
| Clothing                | Damaged Product     |        44 |
| Electronics Accessories | Damaged Product     |       119 |
| Electronics Accessories | Quality Issue       |       104 |
| Electronics Accessories | Not as Described    |        71 |
| Electronics Accessories | Changed Mind        |        43 |
| Electronics Accessories | Wrong Item Received |        39 |
| Home Products           | Damaged Product     |        76 |
| Home Products           | Not as Described    |        31 |
| Home Products           | Quality Issue       |        30 |
| Home Products           | Wrong Item Received |        22 |

## R07: Return rate by category (units)

| category                |   delivered_units |   return_rate_pct |
|:------------------------|------------------:|------------------:|
| Clothing                |             12661 |               4.7 |
| Electronics Accessories |             12653 |               3.9 |
| Jewellery               |             12829 |               3.2 |
| Home Products           |              7443 |               3   |

## R08: Profitability by category (delivered orders, net of returns not netted - gross margin view)

| category                |     revenue |        cogs |   gross_margin_pct |
|:------------------------|------------:|------------:|-------------------:|
| Clothing                | 1.2539e+07  | 7.6333e+06  |               39.1 |
| Home Products           | 7.39712e+06 | 4.14739e+06 |               43.9 |
| Electronics Accessories | 7.08125e+06 | 4.58588e+06 |               35.2 |
| Jewellery               | 6.40961e+06 | 3.74494e+06 |               41.6 |

## R09: Top 10 products by gross profit

| sku     | product_name                            |   gross_profit |
|:--------|:----------------------------------------|---------------:|
| EL-0080 | Fast-Charge Power Bank 10000mAh (Black) |         789632 |
| HM-0040 | Boho LED String Lights (Black)          |         766584 |
| HM-0044 | Scented Candle Set (Blue)               |         442890 |
| JW-0106 | Meenakari Bracelet (Red)                |         351936 |
| JW-0005 | Oxidised Silver Anklet (Gold)           |         324324 |
| CL-0062 | Embroidered T-Shirt (White)             |         304304 |
| CL-0107 | Cotton T-Shirt (Blue)                   |         283214 |
| HM-0039 | Minimal Cushion Cover (Gold)            |         262798 |
| CL-0008 | Linen Palazzo (Gold)                    |         260680 |
| EL-0007 | Slim Bluetooth Speaker (Black)          |         228036 |

## W01: Rank products inside each category by revenue

| category                | product_name                            |          revenue |   rnk |
|:------------------------|:----------------------------------------|-----------------:|------:|
| Clothing                | Embroidered T-Shirt (White)             | 890841           |     1 |
| Clothing                | Cotton T-Shirt (Blue)                   | 852824           |     2 |
| Clothing                | Linen Palazzo (Gold)                    | 620024           |     3 |
| Electronics Accessories | Fast-Charge Power Bank 10000mAh (Black) |      2.81459e+06 |     1 |
| Electronics Accessories | Slim Bluetooth Speaker (Black)          | 641621           |     2 |
| Electronics Accessories | Pro Power Bank 10000mAh (Green)         | 352869           |     3 |
| Home Products           | Boho LED String Lights (Black)          |      1.80792e+06 |     1 |
| Home Products           | Scented Candle Set (Blue)               |      1.05896e+06 |     2 |
| Home Products           | Minimal Cushion Cover (Gold)            | 791267           |     3 |
| Jewellery               | Meenakari Bracelet (Red)                | 977697           |     1 |
| Jewellery               | Oxidised Silver Anklet (Gold)           | 843358           |     2 |
| Jewellery               | Rose Gold Bracelet (Pink)               | 391528           |     3 |

## W02: 7-day moving average of daily orders

| order_day   |   orders |   orders_7d_avg |
|:------------|---------:|----------------:|
| 2026-11-01  |      942 |             942 |
| 2026-11-02  |      871 |             907 |
| 2026-11-03  |      915 |             909 |
| 2026-11-04  |     1188 |             979 |
| 2026-11-05  |     1271 |            1037 |
| 2026-11-06  |     1312 |            1083 |
| 2026-11-07  |     1559 |            1151 |
| 2026-11-08  |     1722 |            1263 |
| 2026-11-09  |      693 |            1237 |
| 2026-11-10  |      692 |            1205 |
| 2026-11-11  |      887 |            1162 |
| 2026-11-12  |      899 |            1109 |
| 2026-11-13  |      845 |            1042 |
| 2026-11-14  |     1023 |             966 |
| 2026-11-15  |      973 |             859 |

## D01: Orphan check: order lines whose order does not exist (expect 0)

|   orphan_lines |
|---------------:|
|              0 |

## D02: Order amount must equal sum of its lines (expect 0 mismatches)

|   mismatched_orders |
|--------------------:|
|                   0 |

## D03: Refund must not exceed order amount (expect 0)

|   over_refunds |
|---------------:|
|              0 |

## D04: Duplicate refund references (expect 0)

|   duplicate_refs |
|-----------------:|
|                0 |

## D05: Cancelled orders must have no shipment (expect 0)

|   cancelled_with_shipment |
|--------------------------:|
|                         0 |
