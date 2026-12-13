-- models/staging/stg_policy_rollout.sql
select
    team_id,
    cast(go_live_date as date) as go_live_date
from {{ source('raw', 'policy_rollout') }}
