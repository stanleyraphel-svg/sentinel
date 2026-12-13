-- models/marts/analytics/sql/mart_cohort_retention.sql: share of each enrolment cohort refunded by month k
with e as (
    select
        enrolment_id,
        enrol_month,
        enrol_date,
        refund_date
    from {{ ref('fct_enrolment') }}
),

k as (
    select cast(range as integer) as months_since from range(0, 13)
)

select
    e.enrol_month as cohort_month,
    k.months_since,
    count(*) as cohort_size,
    count(*) filter (where e.refund_date < e.enrol_date + to_months(k.months_since + 1)) as refunded,
    round(count(*) filter (where e.refund_date < e.enrol_date + to_months(k.months_since + 1)) / count(*), 4)
        as refunded_share
from e
cross join k
where e.enrol_month + to_months(k.months_since + 2) <= date '{{ var("horizon") }}'   -- whole cohort observed
group by e.enrol_month, k.months_since
