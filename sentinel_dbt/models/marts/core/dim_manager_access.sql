-- models/marts/core/dim_manager_access.sql: who may see which team (24 managers, 4 BU heads, the CFO, you)
with teams as (
    select
        team_id,
        bu
    from {{ ref('dim_team') }}
)

select
    lower(team_id) || '.manager@meridian.example' as manager_email,
    team_id,
    'team manager' as access_level
from teams
union all
select
    lower(replace(bu, 'BU-', '')) || '.head@meridian.example',
    team_id,
    'bu head'
from teams
union all
select
    'cfo@meridian.example',
    team_id,
    'cfo'
from teams
union all
select
    lower('{{ env_var("SENTINEL_TEST_EMAIL", "tester@example.com") }}'),
    team_id,
    'tester: BU-North'
from teams
where bu = 'BU-North'
