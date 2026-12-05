-- macros/to_ist.sql: India has no daylight saving, so a fixed offset is exact
{% macro to_ist(utc_ts) %}({{ utc_ts }} + interval '5 hours 30 minutes'){% endmacro %}