-- analyses/q09_counsellors_twice_team_rate.sql: raw rates, before M2's shrinkage; compare the two lists
with c as (
    select
        team_id,
        counsellor_id,
        count(*) filter (where is_matured_30d) as matured,
        count(*) filter (where is_matured_30d and is_refund_30d) as refunds_30d
    from {{ ref('fct_enrolment') }}
    group by team_id, counsellor_id
),

rates as (
    select
        *,
        refunds_30d / nullif(matured, 0) as refund_rate,
        sum(refunds_30d) over (partition by team_id) / sum(matured) over (partition by team_id) as team_rate
    from c
)

select
    team_id, counsellor_id, matured, refunds_30d,
    round(100 * refund_rate, 1) as refund_rate_pct,
    round(100 * team_rate, 1) as team_rate_pct
from rates
where refund_rate > 2 * team_rate and matured >= 30          -- a minimum sample, or noise wins
order by refund_rate / team_rate desc
