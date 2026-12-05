-- models/staging/stg_counsellor_snapshots.sql
select
    counsellor_id,
    name as counsellor_name,
    team_id,
    cast(tenure_months as integer) as tenure_months,
    cast(strptime(snapshot_month || '-01', '%Y-%m-%d') as date) as snapshot_month
from {{ source('raw', 'counsellor_snapshots') }}
