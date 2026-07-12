-- fct_air_quality_history merges on (sensor_id, measured_at); if stg_measurements
-- ever yields duplicates for that pair (e.g. GIOS issuing corrected readings),
-- the merge silently keeps one and the duplicate goes undetected.
select
    sensor_id,
    measured_at,
    count(*) as reading_count
from {{ ref('stg_measurements') }}
where value is not null
group by sensor_id, measured_at
having count(*) > 1
