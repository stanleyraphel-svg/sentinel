-- models/marts/core/fct_audit.sql: the team as of the audit, so row-level security reaches audits too
select
    a.*,
    c.team_id
from {{ ref('stg_call_audits') }} as a
left join {{ ref('int_counsellor_scd2') }} as c
    on a.counsellor_id = c.counsellor_id and a.audited_at >= c.valid_from and a.audited_at < c.valid_to
