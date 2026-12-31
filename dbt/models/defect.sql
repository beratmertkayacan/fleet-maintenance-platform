-- Her arıza raporu bir satır. Kuyruk numarası, raporun yazıldığı günkü numaradır.
{{ config(materialized='table') }}

select
    report_number,
    aircraft_id,
    tail_number,
    operator_code,
    difficulty_date,
    submitted_at,
    jasc_code,
    stage_code,
    total_hours,
    total_cycles,
    part_name,
    part_condition,
    part_location,
    discrepancy
from {{ ref('stg_sdr_737') }}
