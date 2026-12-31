-- Boeing 737 kayıtları: sütunlar yeniden adlandırılır, metinler doğru türe çevrilir.
select
    operatorcontrolnumber as report_number,
    -- Üretici ve seri numarasından üretilen uçak kimliği. Seri numarası boşsa kimlik de boş kalır.
    md5(aircraftmake || '|' || aircraftserialnumber) as aircraft_id,
    aircraftmake as manufacturer,
    aircraftmodel as model,
    aircraftserialnumber as serial_number,
    registrynnumber as tail_number,
    operatordesignator as operator_code,
    to_date(difficultydate, 'MM/DD/YYYY') as difficulty_date,
    submissiondate::timestamptz as submitted_at,
    jasccode as jasc_code,
    stageofoperationcode as stage_code,
    aircrafttotaltime::integer as total_hours,
    aircrafttotalcycles::integer as total_cycles,
    partname as part_name,
    partcondition as part_condition,
    partlocation as part_location,
    discrepancy
from {{ source('raw', 'sdr_report') }}
where aircraftmake = 'BOEING'
  and aircraftmodel like '737%'
