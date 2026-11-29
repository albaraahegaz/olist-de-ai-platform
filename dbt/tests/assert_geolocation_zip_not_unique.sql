-- KEY-09: at least one ZIP prefix maps to multiple coordinates.
-- Fails if geolocation was wrongly deduplicated by ZIP.
select 1 as wrongly_unique
where not exists (
    select 1
    from {{ ref('stg_geolocation') }}
    group by geolocation_zip_code_prefix
    having count(*) > 1
)
