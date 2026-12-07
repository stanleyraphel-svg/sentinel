-- models/intermediate/int_gateway_flagged.sql: flag, never delete
with g as (
    select * from {{ ref('stg_gateway') }}
)

select
    g.*,
    coalesce(
        g.paid_ts - lag(g.paid_ts) over (
            partition by g.enrolment_id, g.instalment_no, g.amount_inr order by g.paid_ts, g.txn_id
        ) <= interval 5 minute,
        false
    ) as is_duplicate_capture,
    e.enrolment_id is null as is_orphan
from g
left join {{ ref('stg_enrolments') }} as e on g.enrolment_id = e.enrolment_id
