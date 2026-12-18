-- analyses/q03_funnel_by_source.sql: conversion and drop-off by lead source, mature months only
select
    lead_source,
    sum(leads) as leads,
    sum(connected) as connected,
    sum(enrolled) as enrolled,
    sum(retained_30d) as retained_30d,
    round(100.0 * sum(connected) / sum(leads), 1) as lead_to_connect_pct,
    round(100.0 * sum(enrolled) / sum(connected), 1) as connect_to_enrol_pct,
    round(100.0 * sum(retained_30d) / sum(enrolled), 1) as enrol_to_retained_pct
from {{ ref('mart_funnel_monthly') }}
where is_mature
group by lead_source
order by enrol_to_retained_pct
