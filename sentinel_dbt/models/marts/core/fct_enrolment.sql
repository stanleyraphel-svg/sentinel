-- models/marts/core/fct_enrolment.sql
with refund as (
    select
        enrolment_id,
        min(refund_date) as refund_date
    from {{ ref('int_refunds_flagged') }}
    where not is_duplicate_refund
    group by enrolment_id
)

select
    e.enrolment_id,
    e.enrol_ts,
    cast(e.enrol_ts as date) as enrol_date,
    cast(date_trunc('month', e.enrol_ts) as date) as enrol_month,
    e.counsellor_id,
    c.team_id,
    t.bu,
    e.program_id,
    l.lead_source,
    e.payment_plan,
    e.down_payment_pct,
    p.list_price_inr,
    coalesce(a.approved_discount_pct, 0) as approved_discount_pct,          -- no approval row = 0% approved
    e.discount_pct,
    e.net_price_inr,
    p.list_price_inr * coalesce(a.approved_discount_pct, 0) // 100 as approved_discount_inr,
    p.list_price_inr * greatest(e.discount_pct - coalesce(a.approved_discount_pct, 0), 0) // 100
        as unapproved_discount_inr,
    m.tenure_months,
    r.refund_date,
    r.refund_date - cast(e.enrol_ts as date) as days_to_refund,
    coalesce(r.refund_date - cast(e.enrol_ts as date) <= 30, false) as is_refund_30d,
    coalesce(r.refund_date - cast(e.enrol_ts as date) <= 14, false) as is_refund_14d,
    r.refund_date is not null as is_refunded,
    cast(e.enrol_ts as date) <= date '{{ var("horizon") }}' - interval 31 day as is_matured_30d
from {{ ref('stg_enrolments') }} as e
left join {{ ref('int_counsellor_scd2') }} as c
    on e.counsellor_id = c.counsellor_id and e.enrol_ts >= c.valid_from and e.enrol_ts < c.valid_to
left join {{ ref('dim_team') }} as t on c.team_id = t.team_id
left join {{ ref('int_program_scd2') }} as p
    on e.program_id = p.program_id and e.enrol_ts >= p.valid_from and e.enrol_ts < p.valid_to
left join {{ ref('int_leads_deduped') }} as l on e.lead_id = l.lead_id
left join {{ ref('stg_discount_approvals') }} as a on e.enrolment_id = a.enrolment_id
left join {{ ref('stg_counsellor_snapshots') }} as m
    on e.counsellor_id = m.counsellor_id and m.snapshot_month = cast(date_trunc('month', e.enrol_ts) as date)
left join refund as r on e.enrolment_id = r.enrolment_id
