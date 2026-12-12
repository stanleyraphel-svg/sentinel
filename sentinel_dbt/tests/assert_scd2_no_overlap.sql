-- tests/assert_scd2_no_overlap.sql
select a.counsellor_id
from {{ ref('int_counsellor_scd2') }} as a
inner join {{ ref('int_counsellor_scd2') }} as b
    on a.counsellor_id = b.counsellor_id and a.valid_from < b.valid_from and a.valid_to > b.valid_from
