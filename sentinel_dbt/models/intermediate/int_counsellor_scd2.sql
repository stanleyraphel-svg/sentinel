-- models/intermediate/int_counsellor_scd2.sql: one row per team spell, half-open [valid_from, valid_to)
with flagged as (
    select
        counsellor_id,
        counsellor_name,
        team_id,
        snapshot_month,
        lag(team_id) over (partition by counsellor_id order by snapshot_month) as prev_team_id
    from {{ ref('stg_counsellor_snapshots') }}
),

spells as (
    select
        counsellor_id,
        counsellor_name,
        team_id,
        snapshot_month as valid_from
    from flagged
    where prev_team_id is null or team_id <> prev_team_id
)

select
    *,
    coalesce(lead(valid_from) over (partition by counsellor_id order by valid_from), date '9999-12-31') as valid_to,
    lead(valid_from) over (partition by counsellor_id order by valid_from) is null as is_current
from spells
