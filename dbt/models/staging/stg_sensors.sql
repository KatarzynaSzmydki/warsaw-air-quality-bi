select
    "Identyfikator stanowiska"::bigint as sensor_id,
    "Identyfikator stacji"::bigint as station_id,
    "Wskaźnik" as param_name,
    "Wskaźnik - wzór" as param_formula,
    "Wskaźnik - kod" as param_code,
    "Id wskaźnika"::bigint as param_id
from {{ source('raw', 'sensors') }}
