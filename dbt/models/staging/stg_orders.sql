select
    "order_id" as order_id,
    "customer_id" as customer_id,
    "order_status" as order_status,
    "order_purchase_timestamp" as order_purchase_timestamp,
    "order_approved_at" as order_approved_at,
    "order_delivered_carrier_date" as order_delivered_carrier_date,
    "order_delivered_customer_date" as order_delivered_customer_date,
    "order_estimated_delivery_date" as order_estimated_delivery_date,
    "flag_delivered_missing_approved_at" as flag_delivered_missing_approved_at,
    "flag_delivered_missing_carrier_date" as flag_delivered_missing_carrier_date,
    "flag_delivered_missing_customer_date" as flag_delivered_missing_customer_date,
    "flag_carrier_before_approval" as flag_carrier_before_approval,
    "flag_delivery_before_carrier" as flag_delivery_before_carrier
from {{ source('olist_staging', 'orders') }}
