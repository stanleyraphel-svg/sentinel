-- tests/assert_enrolment_lookups_complete.sql: every as-of join found its match
select enrolment_id
from {{ ref('fct_enrolment') }}
where team_id is null or list_price_inr is null or lead_source is null or tenure_months is null
