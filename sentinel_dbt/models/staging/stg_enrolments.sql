-- models/staging/stg_enrolments.sql
select
    enrolment_id,
    lead_id,
    counsellor_id,
    program_id,
    strptime(enrol_ist, '%d/%m/%Y %H:%M') as enrol_ts,
    payment_plan,
    cast(down_payment_pct as double) as down_payment_pct,
    cast(discount_pct as integer) as discount_pct,
    cast(net_price_inr as bigint) as net_price_inr
from {{ source('raw', 'enrolments') }}
