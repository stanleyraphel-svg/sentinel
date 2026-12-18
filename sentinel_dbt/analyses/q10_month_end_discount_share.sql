-- analyses/q10_month_end_discount_share.sql
select
    counsellor_id,
    count(*) filter (where unapproved_discount_inr > 0) as over_limit,
    count(*) filter (where unapproved_discount_inr > 0 and day(enrol_date) > day(last_day(enrol_date)) - 3)
        as over_limit_last_3_days,
    round(100.0 * over_limit_last_3_days / nullif(over_limit, 0), 1) as last_3_days_pct
from {{ ref('fct_enrolment') }}
group by counsellor_id
having over_limit >= 3
order by last_3_days_pct desc
