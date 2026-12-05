-- models/staging/stg_loan_disbursements.sql
select
    loan_ref,
    enrolment_id,
    cast(disbursed_on as date) as disbursed_on,
    cast(amount_inr as bigint) as amount_inr
from {{ source('raw', 'loan_disbursements') }}
