-- models/intermediate/int_leads_deduped.sql: one person per 10-digit phone, earliest lead wins
select
    *,
    row_number() over w > 1 as is_duplicate,
    first_value(lead_id) over w as person_lead_id
from {{ ref('stg_leads') }}
window w as (partition by phone_10 order by created_ist, lead_id)
