-- Phase 2 / CAT-03: 13 product rows with no translation, kept not dropped.
select count(*) as unmatched_products
from {{ ref('stg_products') }}
where category_translation_status = 'unmatched_fallback'
having count(*) != 13
