select
    "product_id" as product_id,
    "product_category_name" as product_category_name,
    "product_category_name_english" as product_category_name_english,
    "category_translation_status" as category_translation_status,
    "flag_missing_category" as flag_missing_category,
    "flag_missing_product_physical_attrs" as flag_missing_product_physical_attrs,
    "product_name_length" as product_name_length,
    "product_description_length" as product_description_length,
    "product_photos_qty" as product_photos_qty,
    "product_weight_g" as product_weight_g,
    "product_length_cm" as product_length_cm,
    "product_height_cm" as product_height_cm,
    "product_width_cm" as product_width_cm
from {{ source('olist_staging', 'products') }}
