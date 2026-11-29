select
    product_id,
    product_category_name,
    product_category_name_english,
    category_translation_status,
    flag_missing_category,
    product_name_length,
    product_description_length,
    product_photos_qty,
    product_weight_g,
    product_length_cm,
    product_height_cm,
    product_width_cm
from {{ ref('stg_products') }}
