-- Unmatched Silver categories must be the documented fallback seed only.
select p.product_category_name
from {{ ref('stg_products') }} as p
left join {{ ref('category_translation_fallback') }} as s
    on p.product_category_name = s.product_category_name
where p.category_translation_status = 'unmatched_fallback'
  and s.product_category_name is null
