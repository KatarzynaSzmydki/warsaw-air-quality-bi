select
    station_id,
    station_code,
    station_name,
    latitude,
    longitude,
    commune,
    district,
    voivodeship,
    street
from {{ ref('stg_stations') }}
