select
    count(*) as orders,
    count(distinct customer_id) as customers,
    sum(gmv) as gmv,
    avg(review_score) as avg_review_score
from {{ ref('fct_orders') }}
