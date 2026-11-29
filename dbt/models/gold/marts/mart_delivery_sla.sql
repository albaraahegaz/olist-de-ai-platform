select
    delivery_status,
    count(*) as orders,
    avg(actual_vs_estimated_days) as avg_actual_vs_estimated_days
from {{ ref('int_delivery_performance') }}
where is_sla_eligible
group by 1
