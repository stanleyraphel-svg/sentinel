-- models/marts/core/dim_date.sql: calendar plus India's April–March fiscal year
select
    cast(d as date) as date,
    year(d) as year,
    month(d) as month,
    cast(date_trunc('month', d) as date) as month_start,
    strftime(d, '%b %Y') as month_label,
    'FY' || right(cast(case when month(d) >= 4 then year(d) + 1 else year(d) end as varchar), 2) as fiscal_year,
    day(d) > day(last_day(d)) - 5 as is_last_5_days
from range(timestamp '2024-01-01', timestamp '2026-07-01', interval 1 day) as r (d)
