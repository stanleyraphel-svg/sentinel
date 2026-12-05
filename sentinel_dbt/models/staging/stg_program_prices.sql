-- models/staging/stg_program_prices.sql
select
    program_id,
    program_name,
    level as program_level,
    cast(list_price_inr as bigint) as list_price_inr,
    cast(valid_from as date) as valid_from
from {{ source('raw', 'program_prices') }}
