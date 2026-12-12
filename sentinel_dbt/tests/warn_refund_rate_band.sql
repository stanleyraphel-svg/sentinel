-- tests/warn_refund_rate_band.sql: plausibility, so it warns instead of failing
{{ config(severity = 'warn') }}
select enrol_month, avg(case when is_refund_30d then 1.0 else 0.0 end) as refund_rate_30d
from {{ ref('fct_enrolment') }}
where is_matured_30d
group by enrol_month
having avg(case when is_refund_30d then 1.0 else 0.0 end) not between 0.02 and 0.20
