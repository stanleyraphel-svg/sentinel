-- models/staging/stg_refunds.sql
select
    refund_id,
    enrolment_id,
    cast(strptime(refund_date, '%d-%m-%Y') as date) as refund_date,
    cast(amount_inr as bigint) as amount_inr,
    reason_code
from {{ source('raw', 'refunds') }}
