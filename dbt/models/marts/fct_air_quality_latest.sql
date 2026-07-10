with ranked_measurements as (
    select
        sensor_id,
        measured_at,
        value,
        row_number() over (
            partition by sensor_id
            order by measured_at desc
        ) as rn
    from {{ ref('stg_measurements') }}
    where value is not null
),

latest_measurements as (
    select sensor_id, measured_at, value
    from ranked_measurements
    where rn = 1
)

select
    sensors.station_id,
    sensors.sensor_id,
    sensors.param_code,
    sensors.param_name,
    latest_measurements.value,
    latest_measurements.measured_at,
    aq_index.index_category as station_aq_index_category,
    aq_index.index_calculated_at as station_aq_index_calculated_at
from {{ ref('stg_sensors') }} as sensors
left join latest_measurements
    on latest_measurements.sensor_id = sensors.sensor_id
left join {{ ref('stg_aq_index') }} as aq_index
    on aq_index.station_id = sensors.station_id
