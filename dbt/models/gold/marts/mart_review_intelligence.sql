select
    sentiment,
    count(*) as reviews,
    avg(sentiment_confidence) as avg_confidence,
    max(model_name) as model_name,
    max(model_version) as model_version
from {{ source('gold_ml', 'review_intelligence') }}
group by 1
