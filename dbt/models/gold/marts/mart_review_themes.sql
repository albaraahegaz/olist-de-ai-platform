select
    theme,
    count(*) as mentions,
    count(distinct review_id) as reviews
from {{ source('gold_ml', 'review_themes') }}
group by 1
