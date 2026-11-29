# Olist dbt project

Spark cleaned Bronze → Silver. dbt models Snowflake `OLIST_DB.STAGING` into tested Gold marts for the app and AI.

```text
STAGING (Silver load)
  → STG views          (rename Spark columns, no row drops)
  → INT views          (order rollups, delivery SLA eligibility)
  → GOLD tables        (dims, facts, marts)
```

dbt does **not** reclean data. It tests that Silver still matches the Phase 3 register.

## One-time setup

```powershell
cd dbt
python -m pip install -r requirements.txt
dbt deps
```

Copy `profiles.yml.example` to `%USERPROFILE%\.dbt\profiles.yml` and fill in account, user, and password. Do not commit the real file.

Warehouse: **X-Small**, auto-suspend **60 seconds**.

## Run

```powershell
cd dbt
dbt debug
dbt seed
dbt run
dbt test
dbt docs generate
dbt docs serve
```

`dbt seed` / `dbt run` start `COMPUTE_WH`. It should suspend after the run.

This replaces worksheet Gold tables. After a successful run, Gold comes from dbt only.

## Models

| Layer | Model | Grain / purpose |
|---|---|---|
| Staging | `stg_*` | Same as Silver |
| Intermediate | `int_order_item_rollup` | Totals per order |
| Intermediate | `int_order_payments` | Payments per order |
| Intermediate | `int_order_reviews` | Score per order |
| Intermediate | `int_delivery_performance` | SLA eligibility (TS-07) |
| Gold | `dim_customers` | `customer_id` |
| Gold | `dim_products` | `product_id` |
| Gold | `fct_order_items` | `order_id, order_item_id` |
| Gold | `fct_orders` | `order_id` |
| Mart | `mart_overview` | one KPI row |
| Mart | `mart_sales_monthly` | month |
| Mart | `mart_sales_by_state` | state |
| Mart | `mart_sales_by_category` | English category |
| Mart | `mart_delivery_sla` | early / on_time / late |
| Mart | `mart_reviews` | review score |
| Mart | `mart_payment_mix` | payment_type |

## Seed

`category_translation_fallback` documents the two unmatched Portuguese categories. Spark already applied the fallback in Silver. dbt tests that unmatched products still match this seed.

## Demo for judges

`dbt docs serve` → lineage graph and exposures (`nextjs_overview`, `analytics_assistant`).
