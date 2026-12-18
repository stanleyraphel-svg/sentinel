-- analyses/q02_top3_counsellors_by_bu.sql: retained revenue = net booked on enrolments never refunded
select
    bu,
    counsellor_id,
    sum(net_price_inr) filter (where not is_refunded) as retained_inr,
    row_number() over (partition by bu order by sum(net_price_inr) filter (where not is_refunded) desc) as rank_in_bu
from {{ ref('fct_enrolment') }}
group by bu, counsellor_id
qualify rank_in_bu <= 3
order by bu, rank_in_bu
