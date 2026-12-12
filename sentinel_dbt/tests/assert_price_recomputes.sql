-- tests/assert_price_recomputes.sql: the CRM's net price agrees with the as-of list price
select enrolment_id
from {{ ref('fct_enrolment') }}
where net_price_inr <> list_price_inr * (100 - discount_pct) // 100
