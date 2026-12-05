-- models/staging/stg_call_audits.sql
select
    audit_id,
    call_id,
    counsellor_id,
    cast(audited_at as timestamp) as audited_at,
    score_opening,
    score_needs,
    score_product,
    score_compliance,
    cast(fatal_flag as boolean) as fatal_flag,
    transcript_snippet
from {{ source('raw', 'call_audits') }}
