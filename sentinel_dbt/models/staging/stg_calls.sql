-- models/staging/stg_calls.sql
select
    call_id,
    lead_id,
    counsellor_id,
    {{ to_ist('cast(call_start_utc as timestamp)') }} as call_start_ist,
    duration_sec,
    disposition
from {{ source('raw', 'calls') }}
