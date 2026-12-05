-- models/staging/stg_discount_approvals.sql
select
    approval_id,
    enrolment_id,
    approver_id,
    cast(approved_discount_pct as integer) as approved_discount_pct,
    cast(approved_at as timestamp) as approved_at
from {{ source('raw', 'discount_approvals') }}
