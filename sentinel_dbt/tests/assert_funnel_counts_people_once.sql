-- tests/assert_funnel_counts_people_once.sql: the funnel must not fan out on people with two enrolments
select 'fanout' as problem
where (select sum(leads) from {{ ref('mart_funnel_monthly') }})
   <> (select count(distinct person_lead_id) from {{ ref('int_leads_deduped') }})
