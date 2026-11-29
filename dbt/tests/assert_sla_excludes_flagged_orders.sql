-- TS-07: SLA-eligible rows must not carry timestamp quality flags.
select order_id
from {{ ref('int_delivery_performance') }}
where is_sla_eligible
  and (
      coalesce(flag_carrier_before_approval, false)
      or coalesce(flag_delivery_before_carrier, false)
      or coalesce(flag_delivered_missing_customer_date, false)
  )
