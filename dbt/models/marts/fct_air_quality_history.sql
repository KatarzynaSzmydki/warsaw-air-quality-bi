{{
  config(
    materialized='incremental',
    unique_key=['sensor_id', 'measured_at'],
    incremental_strategy='merge'
  )
}}

select
    sensors.station_id,
    sensors.sensor_id,
    sensors.param_code,
    sensors.param_name,
    measurements.value,
    measurements.measured_at
from {{ ref('stg_measurements') }} as measurements
inner join {{ ref('stg_sensors') }} as sensors
    on sensors.sensor_id = measurements.sensor_id
where measurements.value is not null

{% if is_incremental() %}
    and measurements.measured_at > (
        select coalesce(max(history.measured_at), '1900-01-01'::timestamp)
        from {{ this }} as history
        where history.sensor_id = measurements.sensor_id
    )
{% endif %}
