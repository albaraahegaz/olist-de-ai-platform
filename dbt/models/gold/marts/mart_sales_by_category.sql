select
    coalesce(p.product_category_name_english, 'unknown') as category,
    p.category_translation_status,
    count(*) as items,
    count(distinct i.order_id) as orders,
    sum(i.price) as gmv
from {{ ref('fct_order_items') }} as i
inner join {{ ref('dim_products') }} as p
    on i.product_id = p.product_id
group by 1, 2
