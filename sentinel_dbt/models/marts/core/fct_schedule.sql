-- models/marts/core/fct_schedule.sql: every rupee each learner owes, and when
with base as (
    select
        enrolment_id,
        enrol_ts,
        payment_plan,
        net_price_inr,
        cast(round(net_price_inr * down_payment_pct) as bigint) as first_inr
    from {{ ref('stg_enrolments') }}
)

select
    enrolment_id,
    0 as instalment_no,
    'gateway' as channel,
    enrol_ts as due_ts,
    first_inr as amount_inr
from base

union all

select
    b.enrolment_id,
    k.i,
    'gateway',
    b.enrol_ts + to_months(cast(k.i as integer)),
    case
        when k.i < 12 then (b.net_price_inr - b.first_inr) // 12
        else (b.net_price_inr - b.first_inr) - 11 * ((b.net_price_inr - b.first_inr) // 12)
    end
from base as b
cross join range(1, 13) as k (i)
where b.payment_plan = 'emi'

union all

select
    enrolment_id,
    0,
    'loan_partner',
    enrol_ts + interval 20 day,
    net_price_inr - first_inr
from base
where payment_plan = 'loan'
