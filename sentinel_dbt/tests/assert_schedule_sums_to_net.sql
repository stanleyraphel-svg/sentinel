-- tests/assert_schedule_sums_to_net.sql: instalments add up to the contract, to the rupee
select s.enrolment_id
from {{ ref('fct_schedule') }} as s
inner join {{ ref('stg_enrolments') }} as e on s.enrolment_id = e.enrolment_id
group by s.enrolment_id, e.net_price_inr
having sum(s.amount_inr) <> e.net_price_inr
