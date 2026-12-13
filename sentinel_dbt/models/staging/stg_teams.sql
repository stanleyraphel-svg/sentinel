-- models/staging/stg_teams.sql
select
    team_id,
    team_name,
    bu
from {{ source('raw', 'teams') }}
