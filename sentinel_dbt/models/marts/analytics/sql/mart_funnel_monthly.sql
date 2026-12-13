-- models/marts/analytics/sql/mart_funnel_monthly.sql: people, not leads, move through the funnel
with people as (
    select
        person_lead_id,
        min(created_ist) as first_seen_ist,
        arg_min(lead_source, created_ist) as lead_source
    from {{ ref('int_leads_deduped') }}
    group by person_lead_id
),

connected as (
    select distinct l.person_lead_id
    from {{ ref('stg_calls') }} as c
    inner join {{ ref('int_leads_deduped') }} as l on c.lead_id = l.lead_id
    where c.disposition = 'connected'
),

enrolled as (
    select
        l.person_lead_id,
        f.enrolment_id,
        f.is_refund_30d
    from {{ ref('stg_enrolments') }} as e
    inner join {{ ref('int_leads_deduped') }} as l on e.lead_id = l.lead_id
    inner join {{ ref('fct_enrolment') }} as f on e.enrolment_id = f.enrolment_id
),

paid as (
    select distinct enrolment_id
    from {{ ref('fct_payment') }}
    where instalment_no = 0 and not is_duplicate_capture and not is_orphan
)

select
    cast(date_trunc('month', p.first_seen_ist) as date) as lead_month,
    p.lead_source,
    count(*) as leads,
    count(c.person_lead_id) as connected,
    count(en.enrolment_id) as enrolled,
    count(pd.enrolment_id) as paid,
    count(en.enrolment_id) filter (where not en.is_refund_30d) as retained_30d,
    cast(date_trunc('month', p.first_seen_ist) as date) <= date '{{ var("horizon") }}' - interval 3 month as is_mature
from people as p
left join connected as c on p.person_lead_id = c.person_lead_id
left join enrolled as en on p.person_lead_id = en.person_lead_id
left join paid as pd on en.enrolment_id = pd.enrolment_id
group by all
