select
    "Identyfikator stanowiska"::bigint as sensor_id,
    "Kod stanowiska" as sensor_code,
    "Data" as measured_at,
    "Wartość" as value
from {{ source('raw', 'measurements') }}
