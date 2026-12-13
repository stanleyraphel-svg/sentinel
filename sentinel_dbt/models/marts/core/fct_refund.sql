-- models/marts/core/fct_refund.sql
select
    r.*,
    r.refund_date - cast(e.enrol_ts as date) as days_to_refund
from {{ ref('int_refunds_flagged') }} as r
inner join {{ ref('stg_enrolments') }} as e on r.enrolment_id = e.enrolment_id
