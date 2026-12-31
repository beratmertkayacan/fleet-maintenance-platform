-- Her uçak bir satır: en güncel kaydındaki bilgiler.
{{ config(materialized='table') }}

with ranked as (
    select
        *,
        row_number() over (
            partition by aircraft_id
            order by
                tail_number is null,  -- Kuyruk numarası dolu olan kayıt önce gelir.
                difficulty_date desc,
                submitted_at desc,
                report_number desc
        ) as row_no
    from {{ ref('stg_sdr_737') }}
    where aircraft_id is not null
)

select
    aircraft_id,
    manufacturer,
    model,
    serial_number,
    tail_number
from ranked
where row_no = 1
