-- Project 24 proof: query Spark-registered Lake Database tables
-- from Synapse Serverless SQL (Built-in pool).
-- Do not use OPENROWSET for this proof.

SELECT name FROM sys.databases;

SELECT COUNT(*) AS orders FROM olist_lake.dbo.orders;              -- 99441
SELECT COUNT(*) AS products FROM olist_lake.dbo.products;          -- 32951
SELECT COUNT(*) AS geolocation FROM olist_lake.dbo.geolocation;    -- 1000163

SELECT category_translation_status, COUNT(*) AS n
FROM olist_lake.dbo.products
GROUP BY category_translation_status;
-- Expected: matched 32328, unmatched_fallback 13, missing_category 610

SELECT TOP 20
    order_id,
    order_status,
    flag_delivered_missing_approved_at,
    flag_carrier_before_approval
FROM olist_lake.dbo.orders
WHERE flag_delivered_missing_approved_at = 1
   OR flag_carrier_before_approval = 1;
