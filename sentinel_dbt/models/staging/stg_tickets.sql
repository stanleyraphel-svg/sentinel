-- models/staging/stg_tickets.sql
select
    ticket_id,
    enrolment_id,
    cast(created_at as timestamp) as created_at,
    case
        when lower(category) like '%refund%' then 'refund'
        when lower(category) like '%tech%' then 'tech'
        else lower(trim(category))
    end as category,
    resolution_hours,
    csat
from {{ source('raw', 'tickets') }}
