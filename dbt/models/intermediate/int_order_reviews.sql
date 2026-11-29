select
    order_id,
    count(*) as review_count,
    avg(review_score) as review_score,
    sum(iff(review_comment_message is not null, 1, 0)) as reviews_with_comment
from {{ ref('stg_reviews') }}
group by order_id
