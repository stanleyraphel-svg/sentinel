-- models/intermediate/int_refunds_flagged.sql: the second payout of the same refund is a duplicate
select
    *,
    row_number() over (partition by enrolment_id, amount_inr order by refund_date, refund_id) > 1 as is_duplicate_refund
from {{ ref('stg_refunds') }}
