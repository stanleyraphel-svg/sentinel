-- analyses/q07_emi_longest_streak.sql: longest unbroken run of paid EMIs per learner (gaps and islands)
with paid as (
    select distinct enrolment_id, instalment_no
    from {{ ref('fct_payment') }}
    where channel = 'gateway' and instalment_no > 0 and not is_duplicate_capture and not is_orphan
),

islands as (
    select
        enrolment_id,
        instalment_no - row_number() over (partition by enrolment_id order by instalment_no) as island
    from paid
)

select enrolment_id, max(streak) as longest_streak
from (select enrolment_id, island, count(*) as streak from islands group by enrolment_id, island) as runs
group by enrolment_id
order by longest_streak desc, enrolment_id
