-- analyses/q08_days_to_refund_quantiles.sql
select
    payment_plan,
    count(*) as refunds,
    quantile_cont(days_to_refund, 0.5) as median_days,
    quantile_cont(days_to_refund, 0.9) as p90_days
from {{ ref('fct_enrolment') }}
where is_refunded
group by payment_plan
order by median_days
