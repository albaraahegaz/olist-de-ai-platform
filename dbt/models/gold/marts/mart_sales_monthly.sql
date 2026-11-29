select
    date_trunc('month', order_purchase_timestamp) as month,
    count(*) as orders,
    count(distinct customer_id) as customers,
    sum(gmv) as gmv,
    sum(payment_value) as payment_value
from {{ ref('fct_orders') }}
group by 1
