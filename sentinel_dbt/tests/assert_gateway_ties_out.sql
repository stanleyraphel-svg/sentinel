-- tests/assert_gateway_ties_out.sql: every raw rupee reaches the mart, month by month in IST
with raw as (
    select
        date_trunc('month', {{ to_ist("strptime(json ->> 'captured_at', '%Y-%m-%dT%H:%M:%SZ')") }}) as m,
        sum(coalesce(cast(json ->> 'amt' as bigint), {{ paise_to_inr("json ->> 'amount_paise'") }})) as inr
    from {{ source('raw', 'gateway') }}
    group by 1
),

mart as (
    select date_trunc('month', paid_ts) as m, sum(amount_inr) as inr
    from {{ ref('fct_payment') }}
    where channel = 'gateway'
    group by 1
)

select *
from raw full outer join mart using (m)
where coalesce(raw.inr, 0) <> coalesce(mart.inr, 0)
