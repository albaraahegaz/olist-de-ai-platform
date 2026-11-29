"""Generate the Phase 4 Silver / Lake Database Synapse notebook."""

from pathlib import Path

import nbformat as nbf

ROOT = Path(__file__).resolve().parents[1]
OUTPUTS = [
    ROOT / "synapse" / "notebooks" / "04_silver_lake_database.ipynb",
    Path(r"C:\Users\Mosta\Downloads\04_silver_lake_database.ipynb"),
]


def md(text: str):
    return nbf.v4.new_markdown_cell(text.strip("\n") + "\n")


def code(text: str):
    return nbf.v4.new_code_cell(text.strip("\n") + "\n")


cells = [
    md(
        """
# Phase 4: Silver Transformations and Lake Database

## Objective
Apply the locked Phase 1–3 cleaning rules, write cleaned datasets to ADLS Silver as Parquet, and register Spark tables in a Lake Database so the same tables are queryable from Synapse Serverless SQL.

## Project 24 proof
A table created in Synapse Spark must be visible and queryable through Serverless SQL using shared metadata. Do **not** use `OPENROWSET` for the judge proof.

## Locked rules used here
- Bronze CSVs are not modified.
- No rows are deleted.
- Missing timestamps stay NULL. Delivered-order defects and out-of-order timestamps are flagged, not rewritten.
- Products with NULL category (610) and unmatched categories (13) are kept.
- Source typos `product_name_lenght` / `product_description_lenght` are renamed only in Silver.
- Geolocation is not deduplicated by ZIP prefix.
- `customer_unique_id` is not treated as a unique key.
- `payment_type = not_defined` is kept as-is.

## Before you run
1. Create a **private** container named `silver` on storage account `depiprojectdata` if it does not already exist. This is a folder in existing storage, not a new service.
2. Attach Spark pool `sparkdepi` only when you are ready to run.
3. After the notebook succeeds, run the Serverless SQL cell in a **Built-in** SQL script, then **end the Spark session** in Monitor.
"""
    ),
    md(
        """
## 1. Load the Bronze datasets

Same robust CSV read as Phase 3. Review comments can contain quoted commas and newlines.
"""
    ),
    code(
        """
from pyspark.sql import functions as F
from pyspark.sql import types as T

BRONZE_PATH = "abfss://bronze@depiprojectdata.dfs.core.windows.net/"
SILVER_PATH = "abfss://silver@depiprojectdata.dfs.core.windows.net/"
LAKE_DB = "olist_lake"
LAKE_DB_LOCATION = SILVER_PATH + "lake_db/"

EXPECTED_ROW_COUNTS = {
    "orders": 99441,
    "customers": 99441,
    "order_items": 112650,
    "payments": 103886,
    "reviews": 99224,
    "products": 32951,
    "sellers": 3095,
    "geolocation": 1000163,
    "category_translation": 71,
}

CATEGORY_FALLBACK = {
    "portateis_cozinha_e_preparadores_de_alimentos": "portable_kitchen_food_preparators",
    "pc_gamer": "pc_gamer",
}

def load_csv(filename):
    return (
        spark.read
        .option("header", True)
        .option("inferSchema", True)
        .option("multiLine", True)
        .option("escape", '"')
        .csv(BRONZE_PATH + filename)
    )

def parse_timestamps(df, columns):
    for column_name in columns:
        df = df.withColumn(column_name, F.to_timestamp(F.col(column_name)))
    return df

def assert_count(name, df):
    actual = df.count()
    expected = EXPECTED_ROW_COUNTS[name]
    if actual != expected:
        raise ValueError(f"{name}: expected {expected:,} rows, got {actual:,}. Silver must not drop rows.")
    print(f"[OK] {name}: {actual:,} rows")
    return actual

orders_df = load_csv("olist_orders_dataset.csv")
customers_df = load_csv("olist_customers_dataset.csv")
geolocation_df = load_csv("olist_geolocation_dataset.csv")
order_items_df = load_csv("olist_order_items_dataset.csv")
payments_df = load_csv("olist_order_payments_dataset.csv")
reviews_df = load_csv("olist_order_reviews_dataset.csv")
products_df = load_csv("olist_products_dataset.csv")
sellers_df = load_csv("olist_sellers_dataset.csv")
category_translation_df = load_csv("product_category_name_translation.csv")

print("All nine Bronze datasets loaded. Bronze was not modified.")
"""
    ),
    md(
        """
## 2. Orders: parse timestamps and add quality flags

- Leave missing timestamps as NULL.
- Do not swap or impute dates.
- Do not recode `order_status`.
- Flag only delivered-order missing dates and invalid sequences.
"""
    ),
    code(
        """
order_timestamp_columns = [
    "order_purchase_timestamp",
    "order_approved_at",
    "order_delivered_carrier_date",
    "order_delivered_customer_date",
    "order_estimated_delivery_date",
]

orders_df = parse_timestamps(orders_df, order_timestamp_columns)

is_delivered = F.col("order_status") == "delivered"

orders_df = (
    orders_df
    .withColumn(
        "flag_delivered_missing_approved_at",
        is_delivered & F.col("order_approved_at").isNull()
    )
    .withColumn(
        "flag_delivered_missing_carrier_date",
        is_delivered & F.col("order_delivered_carrier_date").isNull()
    )
    .withColumn(
        "flag_delivered_missing_customer_date",
        is_delivered & F.col("order_delivered_customer_date").isNull()
    )
    .withColumn(
        "flag_carrier_before_approval",
        F.col("order_delivered_carrier_date").isNotNull()
        & F.col("order_approved_at").isNotNull()
        & (F.col("order_delivered_carrier_date") < F.col("order_approved_at"))
    )
    .withColumn(
        "flag_delivery_before_carrier",
        F.col("order_delivered_customer_date").isNotNull()
        & F.col("order_delivered_carrier_date").isNotNull()
        & (F.col("order_delivered_customer_date") < F.col("order_delivered_carrier_date"))
    )
)

assert_count("orders", orders_df)
"""
    ),
    code(
        """
print("Order quality flag counts (expected: 14, 2, 8, 1359, 23)")

flag_columns = [
    "flag_delivered_missing_approved_at",
    "flag_delivered_missing_carrier_date",
    "flag_delivered_missing_customer_date",
    "flag_carrier_before_approval",
    "flag_delivery_before_carrier",
]

display(
    orders_df.agg(*[
        F.sum(F.col(c).cast("int")).alias(c)
        for c in flag_columns
    ])
)
"""
    ),
    md(
        """
## 3. Products: keep missing and unmatched categories

- Rename source typos only in Silver.
- Left-join translation. Never drop products.
- NULL category → English `unknown`, status `missing_category`.
- Two unmatched names use the documented fallback map.
"""
    ),
    code(
        """
products_df = (
    products_df
    .withColumnRenamed("product_name_lenght", "product_name_length")
    .withColumnRenamed("product_description_lenght", "product_description_length")
)

fallback_df = spark.createDataFrame(
    list(CATEGORY_FALLBACK.items()),
    ["product_category_name", "fallback_english"]
)

products_df = (
    products_df
    .join(
        category_translation_df.select(
            "product_category_name",
            F.col("product_category_name_english").alias("translated_english")
        ),
        "product_category_name",
        "left"
    )
    .join(fallback_df, "product_category_name", "left")
    .withColumn("flag_missing_category", F.col("product_category_name").isNull())
    .withColumn(
        "flag_missing_product_physical_attrs",
        F.col("product_weight_g").isNull()
        | F.col("product_length_cm").isNull()
        | F.col("product_height_cm").isNull()
        | F.col("product_width_cm").isNull()
    )
    .withColumn(
        "category_translation_status",
        F.when(F.col("product_category_name").isNull(), F.lit("missing_category"))
         .when(F.col("translated_english").isNotNull(), F.lit("matched"))
         .otherwise(F.lit("unmatched_fallback"))
    )
    .withColumn(
        "product_category_name_english",
        F.when(F.col("product_category_name").isNull(), F.lit("unknown"))
         .when(F.col("translated_english").isNotNull(), F.col("translated_english"))
         .otherwise(F.coalesce(F.col("fallback_english"), F.col("product_category_name")))
    )
    .drop("translated_english", "fallback_english")
)

assert_count("products", products_df)

print("Expected category_translation_status: matched 32328, unmatched_fallback 13, missing_category 610")
display(
    products_df
    .groupBy("category_translation_status")
    .count()
    .orderBy("category_translation_status")
)
"""
    ),
    md(
        """
## 4. Remaining tables: types only, no row drops

Keep optional review text as NULL. Keep `not_defined` payments. Do not deduplicate geolocation.
"""
    ),
    code(
        """
order_items_df = (
    order_items_df
    .withColumn("order_item_id", F.col("order_item_id").cast("int"))
    .withColumn("price", F.col("price").cast("double"))
    .withColumn("freight_value", F.col("freight_value").cast("double"))
)
order_items_df = parse_timestamps(order_items_df, ["shipping_limit_date"])

payments_df = (
    payments_df
    .withColumn("payment_sequential", F.col("payment_sequential").cast("int"))
    .withColumn("payment_installments", F.col("payment_installments").cast("int"))
    .withColumn("payment_value", F.col("payment_value").cast("double"))
)

reviews_df = reviews_df.withColumn("review_score", F.col("review_score").cast("int"))
reviews_df = parse_timestamps(reviews_df, ["review_creation_date", "review_answer_timestamp"])

silver_tables = {
    "orders": orders_df,
    "customers": customers_df,
    "order_items": order_items_df,
    "payments": payments_df,
    "reviews": reviews_df,
    "products": products_df,
    "sellers": sellers_df,
    "geolocation": geolocation_df,
    "category_translation": category_translation_df,
}

print("Typed remaining tables. No filters applied.")
"""
    ),
    md(
        """
## 5. Validate row counts and candidate keys

Silver grain must match Bronze. Candidate keys must still be unique.
"""
    ),
    code(
        """
print("Row-count validation")
for name, df in silver_tables.items():
    assert_count(name, df)

candidate_keys = {
    "orders": ["order_id"],
    "customers": ["customer_id"],
    "order_items": ["order_id", "order_item_id"],
    "payments": ["order_id", "payment_sequential"],
    "products": ["product_id"],
    "sellers": ["seller_id"],
    "category_translation": ["product_category_name"],
}

print("\\nCandidate-key uniqueness (duplicate groups must be 0)")
for name, keys in candidate_keys.items():
    duplicate_groups = (
        silver_tables[name]
        .groupBy(*keys)
        .count()
        .filter(F.col("count") > 1)
        .count()
    )
    print(f"{name} {keys}: {duplicate_groups} duplicate key groups")
    if duplicate_groups != 0:
        raise ValueError(f"{name} has duplicate candidate keys")
"""
    ),
    md(
        """
## 6. Write Silver Parquet and register Lake Database tables

This is the Project 24 registration step: Spark creates `olist_lake` tables that Serverless SQL should see through shared metadata.
"""
    ),
    code(
        """
spark.sql(f"CREATE DATABASE IF NOT EXISTS {LAKE_DB} LOCATION '{LAKE_DB_LOCATION}'")
print(f"Lake database ready: {LAKE_DB}")

def publish_table(name, df):
    path = SILVER_PATH + name
    (
        df.write
        .mode("overwrite")
        .format("parquet")
        .option("compression", "snappy")
        .save(path)
    )
    spark.sql(f"DROP TABLE IF EXISTS {LAKE_DB}.{name}")
    spark.sql(
        f"CREATE TABLE {LAKE_DB}.{name} USING PARQUET LOCATION '{path}'"
    )
    registered_count = spark.sql(
        f"SELECT COUNT(*) AS n FROM {LAKE_DB}.{name}"
    ).collect()[0]["n"]
    print(f"[PUBLISHED] {LAKE_DB}.{name} -> {path} ({registered_count:,} rows)")

for name, df in silver_tables.items():
    publish_table(name, df)
"""
    ),
    md(
        """
## 7. Spark-side proof

Screenshot this output. Then query the **same table names** from Serverless SQL.
"""
    ),
    code(
        """
print("Tables registered in the Lake Database:")
display(spark.sql(f"SHOW TABLES IN {LAKE_DB}"))

print("Spark counts from registered tables:")
display(
    spark.sql(
        f\"\"\"
        SELECT 'orders' AS table_name, COUNT(*) AS row_count FROM {LAKE_DB}.orders
        UNION ALL
        SELECT 'customers', COUNT(*) FROM {LAKE_DB}.customers
        UNION ALL
        SELECT 'order_items', COUNT(*) FROM {LAKE_DB}.order_items
        UNION ALL
        SELECT 'payments', COUNT(*) FROM {LAKE_DB}.payments
        UNION ALL
        SELECT 'reviews', COUNT(*) FROM {LAKE_DB}.reviews
        UNION ALL
        SELECT 'products', COUNT(*) FROM {LAKE_DB}.products
        UNION ALL
        SELECT 'sellers', COUNT(*) FROM {LAKE_DB}.sellers
        UNION ALL
        SELECT 'geolocation', COUNT(*) FROM {LAKE_DB}.geolocation
        UNION ALL
        SELECT 'category_translation', COUNT(*) FROM {LAKE_DB}.category_translation
        \"\"\"
    )
)

print("Product translation status from the Spark-registered products table:")
display(
    spark.sql(
        f\"\"\"
        SELECT category_translation_status, COUNT(*) AS n
        FROM {LAKE_DB}.products
        GROUP BY category_translation_status
        ORDER BY category_translation_status
        \"\"\"
    )
)
"""
    ),
    md(
        """
## 8. Serverless SQL proof and shutdown

Open a **new SQL script** connected to the **Built-in serverless** pool (not Spark). Paste the queries below.

If `olist_lake.dbo.orders` fails, run `SELECT name FROM sys.databases;`, then `USE olist_lake;` and `SELECT COUNT(*) FROM orders;`.

Do **not** use `OPENROWSET` for this proof.

```sql
SELECT name FROM sys.databases;

SELECT COUNT(*) AS orders FROM olist_lake.dbo.orders;        -- 99441
SELECT COUNT(*) AS products FROM olist_lake.dbo.products;    -- 32951
SELECT COUNT(*) AS geolocation FROM olist_lake.dbo.geolocation; -- 1000163

SELECT category_translation_status, COUNT(*) AS n
FROM olist_lake.dbo.products
GROUP BY category_translation_status;

SELECT TOP 20
    order_id,
    order_status,
    flag_delivered_missing_approved_at,
    flag_carrier_before_approval
FROM olist_lake.dbo.orders
WHERE flag_delivered_missing_approved_at = 1
   OR flag_carrier_before_approval = 1;
```

When Spark and SQL both succeed, **end the Spark session** in Monitor. Closing the browser is not enough. Do not delete storage, the lake database, or the Spark pool definition.
"""
    ),
]


def main() -> None:
    nb = nbf.v4.new_notebook()
    nb["metadata"] = {
        "kernelspec": {
            "display_name": "Synapse PySpark",
            "language": "python",
            "name": "synapse_pyspark",
        },
        "language_info": {"name": "python"},
    }
    nb["cells"] = cells
    for output in OUTPUTS:
        output.parent.mkdir(parents=True, exist_ok=True)
        nbf.write(nb, output)
        print(output)


if __name__ == "__main__":
    main()
