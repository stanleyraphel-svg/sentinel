-- models/intermediate/int_quarantine.sql: every row kept out of counsellor-level or revenue work, with its reason
select
    'stg_calls' as source_model,
    call_id as record_id,
    'missing counsellor_id' as reason
from {{ ref('stg_calls') }}
where counsellor_id is null
union all
select
    'stg_gateway' as source_model,
    txn_id as record_id,
    'unknown enrolment_id' as reason
from {{ ref('int_gateway_flagged') }}
where is_orphan
