-- Returns a row for every key the gateway sends that nobody agreed to receive.
with seen as (
    select distinct unnest(json_keys(json)) as json_key
    from {{ source('raw', 'gateway') }}
)
select json_key
from seen
where json_key not in ('txn_id', 'enrolment_id', 'instalment_no', 'captured_at', 'method', 'amt',
    'amount_paise')  -- added Day 4: first seen 1 Mar 2025 IST (28 Feb 18:30 UTC); unit = paise, not rupees