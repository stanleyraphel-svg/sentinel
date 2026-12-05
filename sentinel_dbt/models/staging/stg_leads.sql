-- models/staging/stg_leads.sql
select
    lead_id,
    strptime(created_ist, '%d/%m/%Y %H:%M') as created_ist,
    name as lead_name,
    lower(trim(email)) as email,
    right(regexp_replace(phone, '[^0-9]', '', 'g'), 10) as phone_10,
    source as lead_source,
    utm_campaign,
    utm_content,
    filename as source_file
from {{ source('raw', 'leads') }}
