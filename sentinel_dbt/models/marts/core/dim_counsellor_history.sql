-- models/marts/core/dim_counsellor_history.sql: the full SCD2, for audits and as-of questions
select * from {{ ref('int_counsellor_scd2') }}
