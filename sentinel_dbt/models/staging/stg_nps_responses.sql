-- models/staging/stg_nps_responses.sql
select
    response_id,
    enrolment_id,
    cast(responded_at as date) as responded_at,
    cast(nps_score as integer) as nps_score,
    cast(rate_content as integer) as rate_content,
    cast(rate_faculty as integer) as rate_faculty,
    cast(rate_support as integer) as rate_support,
    cast(rate_career_services as integer) as rate_career_services,
    cast(rate_value_for_money as integer) as rate_value_for_money,
    coalesce(verbatim, '') as verbatim
from {{ source('raw', 'nps_responses') }}
