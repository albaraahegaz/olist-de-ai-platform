select
    "product_category_name" as product_category_name,
    "product_category_name_english" as product_category_name_english
from {{ source('olist_staging', 'category_translation') }}
