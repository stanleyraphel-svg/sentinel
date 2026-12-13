-- models/marts/core/fct_payment.sql: incremental, with a lookback wide enough for late loan money
{{ config(
    materialized = 'incremental',
    unique_key = 'payment_id',
    incremental_strategy = 'delete+insert',
    on_schema_change = 'fail'
) }}

with payments as (
    select
        txn_id as payment_id,
        enrolment_id,
        instalment_no,
        paid_ts,
        amount_inr,
        'gateway' as channel,
        is_duplicate_capture,
        is_orphan
    from {{ ref('int_gateway_flagged') }}
    union all
    select
        loan_ref,
        enrolment_id,
        0,
        cast(disbursed_on as timestamp),
        amount_inr,
        'loan_partner',
        false,
        false
    from {{ ref('stg_loan_disbursements') }}
)

select
    p.*,
    cast(p.paid_ts as date) as paid_date,
    e.team_id
from payments as p
left join {{ ref('fct_enrolment') }} as e on p.enrolment_id = e.enrolment_id
{% if is_incremental() %}
    where p.paid_ts >= (select max(t.paid_ts) from {{ this }} as t) - interval {{ var('lookback_days') }} day
{% endif %}
