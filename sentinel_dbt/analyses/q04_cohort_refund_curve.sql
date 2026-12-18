-- analyses/q04_cohort_refund_curve.sql: share refunded within d days, per monthly cohort
with periods as (
    select cast(range as integer) as days from range(0, 121, 15)
)

select
    e.enrol_month,
    p.days,
    count(*) as cohort_size,
    round(100.0 * count(*) filter (where e.days_to_refund <= p.days) / count(*), 2) as refunded_pct
from {{ ref('fct_enrolment') }} as e
cross join periods as p
where e.enrol_month + interval 1 month + to_days(p.days) <= date '{{ var("horizon") }}'   -- fully observed
group by e.enrol_month, p.days
order by e.enrol_month, p.days
