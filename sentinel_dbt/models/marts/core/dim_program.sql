-- models/marts/core/dim_program.sql: current attributes only; prices live in the fact, as of each sale
select
    program_id,
    program_name,
    program_level
from {{ ref('int_program_scd2') }}
qualify row_number() over (partition by program_id order by valid_from desc) = 1
