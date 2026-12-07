-- models/intermediate/int_program_scd2.sql: list-price history, half-open intervals
select
    program_id,
    program_name,
    program_level,
    list_price_inr,
    valid_from,
    coalesce(lead(valid_from) over (partition by program_id order by valid_from), date '9999-12-31') as valid_to
from {{ ref('stg_program_prices') }}
