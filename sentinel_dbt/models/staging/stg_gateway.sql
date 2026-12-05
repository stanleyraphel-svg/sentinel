-- models/staging/stg_gateway.sql
select
    json ->> 'txn_id' as txn_id,
    json ->> 'enrolment_id' as enrolment_id,
    cast(json ->> 'instalment_no' as integer) as instalment_no,
    {{ to_ist("strptime(json ->> 'captured_at', '%Y-%m-%dT%H:%M:%SZ')") }} as paid_ts,
    -- amt (rupees) until Feb 2025, amount_paise from Mar 2025: same money, new name, new unit
    coalesce(cast(json ->> 'amt' as bigint), {{ paise_to_inr("json ->> 'amount_paise'") }}) as amount_inr,
    json ->> 'method' as payment_method,
    filename as source_file
from {{ source('raw', 'gateway') }}
