select
    review_score,
    count(*) as reviews,
    sum(iff(review_comment_message is not null, 1, 0)) as with_comment
from {{ ref('stg_reviews') }}
group by 1
