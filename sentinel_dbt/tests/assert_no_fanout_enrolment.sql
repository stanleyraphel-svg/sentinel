-- tests/assert_no_fanout_enrolment.sql: a join that duplicates enrolments inflates revenue silently
select 'fanout' as problem
where (select count(*) from {{ ref('fct_enrolment') }}) <> (select count(*) from {{ ref('stg_enrolments') }})
