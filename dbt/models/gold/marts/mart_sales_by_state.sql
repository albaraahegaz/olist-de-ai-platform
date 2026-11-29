select
    c.customer_state,
    count(*) as orders,
    count(distinct o.customer_id) as customers,
    sum(o.gmv) as gmv
from {{ ref('fct_orders') }} as o
inner join {{ ref('dim_customers') }} as c
    on o.customer_id = c.customer_id
group by 1
