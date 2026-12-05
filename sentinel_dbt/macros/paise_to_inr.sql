-- macros/paise_to_inr.sql: integer division keeps money whole
{% macro paise_to_inr(paise) %}(cast({{ paise }} as bigint) // 100){% endmacro %}