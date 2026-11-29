-- TS-07: chronological / SLA metrics exclude flagged invalid sequences.
-- Rows stay in Gold facts; they are marked not_eligible here.

select
    order_id,
    order_status,
    order_purchase_timestamp,
    order_delivered_customer_date,
    order_estimated_delivery_date,
    flag_delivered_missing_approved_at,
    flag_delivered_missing_carrier_date,
    flag_delivered_missing_customer_date,
    flag_carrier_before_approval,
    flag_delivery_before_carrier,
    datediff(
        'day',
        cast(order_estimated_delivery_date as date),
        cast(order_delivered_customer_date as date)
    ) as actual_vs_estimated_days,
    (
        order_status = 'delivered'
        and coalesce(flag_delivered_missing_customer_date, false) = false
        and coalesce(flag_carrier_before_approval, false) = false
        and coalesce(flag_delivery_before_carrier, false) = false
        and order_delivered_customer_date is not null
        and order_estimated_delivery_date is not null
    ) as is_sla_eligible,
    case
        when not (
            order_status = 'delivered'
            and coalesce(flag_delivered_missing_customer_date, false) = false
            and coalesce(flag_carrier_before_approval, false) = false
            and coalesce(flag_delivery_before_carrier, false) = false
            and order_delivered_customer_date is not null
            and order_estimated_delivery_date is not null
        ) then 'not_eligible'
        when datediff(
            'day',
            cast(order_estimated_delivery_date as date),
            cast(order_delivered_customer_date as date)
        ) < 0 then 'early'
        when datediff(
            'day',
            cast(order_estimated_delivery_date as date),
            cast(order_delivered_customer_date as date)
        ) = 0 then 'on_time'
        else 'late'
    end as delivery_status
from {{ ref('stg_orders') }}
