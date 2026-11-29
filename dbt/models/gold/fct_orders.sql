select
    o.order_id,
    o.customer_id,
    o.order_status,
    o.order_purchase_timestamp,
    o.order_approved_at,
    o.order_delivered_carrier_date,
    o.order_delivered_customer_date,
    o.order_estimated_delivery_date,
    o.flag_delivered_missing_approved_at,
    o.flag_delivered_missing_carrier_date,
    o.flag_delivered_missing_customer_date,
    o.flag_carrier_before_approval,
    o.flag_delivery_before_carrier,
    d.is_sla_eligible,
    d.delivery_status,
    d.actual_vs_estimated_days,
    coalesce(i.items_count, 0) as items_count,
    coalesce(i.gmv, 0) as gmv,
    coalesce(i.freight, 0) as freight,
    coalesce(p.payment_value, 0) as payment_value,
    r.review_score
from {{ ref('stg_orders') }} as o
left join {{ ref('int_order_item_rollup') }} as i
    on o.order_id = i.order_id
left join {{ ref('int_order_payments') }} as p
    on o.order_id = p.order_id
left join {{ ref('int_order_reviews') }} as r
    on o.order_id = r.order_id
left join {{ ref('int_delivery_performance') }} as d
    on o.order_id = d.order_id
