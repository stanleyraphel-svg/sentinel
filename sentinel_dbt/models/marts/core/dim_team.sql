-- models/marts/core/dim_team.sql
select
    t.team_id,
    t.team_name,
    t.bu,
    p.go_live_date
from {{ ref('stg_teams') }} as t
left join {{ ref('stg_policy_rollout') }} as p on t.team_id = p.team_id
