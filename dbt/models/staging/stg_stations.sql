select
    "Identyfikator stacji"::bigint as station_id,
    "Kod stacji" as station_code,
    "Nazwa stacji" as station_name,
    "WGS84 φ N"::double as latitude,
    "WGS84 λ E"::double as longitude,
    "Identyfikator miasta"::bigint as city_id,
    "Nazwa miasta" as city_name,
    "Gmina" as commune,
    "Powiat" as district,
    "Województwo" as voivodeship,
    "Ulica" as street
from {{ source('raw', 'stations') }}
