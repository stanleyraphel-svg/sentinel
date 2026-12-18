-- analyses/q06_leakage_pareto_by_program.sql: programs that make up 80% of controllable leakage
with by_program as (
    select
        e.program_id,
        p.program_name,
        sum(e.unapproved_discount_inr) + coalesce(sum(e.net_price_inr) filter (where e.is_refunded), 0) as leakage_inr
    from {{ ref('fct_enrolment') }} as e
    inner join {{ ref('dim_program') }} as p on e.program_id = p.program_id
    group by e.program_id, p.program_name
),

ranked as (
    select
        *,
        sum(leakage_inr) over (order by leakage_inr desc rows between unbounded preceding and current row) as running_inr,
        sum(leakage_inr) over () as total_inr
    from by_program
)

select program_id, program_name, leakage_inr, round(100.0 * running_inr / total_inr, 1) as cumulative_pct
from ranked
where running_inr - leakage_inr < 0.8 * total_inr          -- every program up to and including the one that crosses 80%
order by leakage_inr desc
