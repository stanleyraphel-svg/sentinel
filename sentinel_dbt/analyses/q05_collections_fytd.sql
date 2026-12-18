-- analyses/q05_collections_fytd.sql: collections year-to-date on India's April–March fiscal year
with monthly as (
    select d.fiscal_year, d.month_start, sum(p.amount_inr) as collections_inr
    from {{ ref('fct_payment') }} as p
    inner join {{ ref('dim_date') }} as d on p.paid_date = d.date
    where not p.is_duplicate_capture and not p.is_orphan
    group by d.fiscal_year, d.month_start
)

select
    fiscal_year, month_start, collections_inr,
    sum(collections_inr) over (
        partition by fiscal_year order by month_start rows between unbounded preceding and current row
    ) as fytd_inr
from monthly
order by month_start
