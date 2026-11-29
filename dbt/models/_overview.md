{% docs __overview__ %}
# Olist dbt warehouse

Spark already cleaned Bronze to Silver and registered the Lake Database.
dbt starts after that load: `OLIST_DB.STAGING` → staging views → intermediate grain → Gold facts, dimensions, and marts.

dbt does **not** drop rows, fix timestamps, or recode categories. Those rules live in the Phase 3 decision register and the Phase 4 Spark notebook.

dbt **does**:

- Normalize Spark lowercase column names
- Build analytics grains (item, order, monthly, state, category)
- Apply TS-07: delivery SLA metrics exclude flagged timestamp sequences
- Test that Silver still matches the register (keys, non-negative amounts, `not_defined` payments kept, 13 unmatched categories)

Lineage to show judges: `source (STAGING)` → `stg_*` → `int_*` → `fct_*` / `dim_*` → `mart_*` → FastAPI / Next.js exposures.
{% enddocs %}
