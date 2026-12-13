-- models/marts/core/dim_counsellor.sql: type 1, one row per counsellor, for slicing
select
    counsellor_id,
    counsellor_name,
    team_id as current_team_id
from {{ ref('int_counsellor_scd2') }}
where is_current
