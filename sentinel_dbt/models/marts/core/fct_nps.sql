-- models/marts/core/fct_nps.sql
select * from {{ ref('stg_nps_responses') }}
