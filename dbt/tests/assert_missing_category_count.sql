-- CAT-02: 610 products with NULL category, kept not dropped.
select count(*) as missing_category_products
from {{ ref('stg_products') }}
where category_translation_status = 'missing_category'
having count(*) != 610
