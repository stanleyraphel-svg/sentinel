-- analyses/q01_mom_growth_by_bu.sql: month-on-month growth in net booked revenue, by BU
with monthly as (
    select bu, enrol_month, sum(net_price_inr) as net_booked_inr
    from {{ ref('fct_enrolment') }}
    group by bu, enrol_month
),

with_prev as (
    select *, lag(net_booked_inr) over (partition by bu order by enrol_month) as prev_month_inr
    from monthly
)

select
    bu, enrol_month, net_booked_inr, prev_month_inr,
    round(100.0 * (net_booked_inr - prev_month_inr) / prev_month_inr, 1) as mom_growth_pct
from with_prev
order by bu, enrol_month
