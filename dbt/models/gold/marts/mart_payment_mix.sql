select
    payment_type,
    count(*) as payments,
    sum(payment_value) as payment_value
from {{ ref('stg_payments') }}
group by 1
