select
    order_id,
    count(*) as items_count,
    sum(price) as gmv,
    sum(freight_value) as freight
from {{ ref('stg_order_items') }}
group by order_id
