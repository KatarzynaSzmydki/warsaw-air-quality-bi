select
    "station_id_requested" as station_id,
    "Data wykonania obliczeń indeksu" as index_calculated_at,
    "Wartość indeksu" as index_value,
    "Nazwa kategorii indeksu" as index_category,
    "Status indeksu ogólnego dla stacji pomiarowej" as index_status,
    "Kod zanieczyszczenia krytycznego" as critical_pollutant_code
from {{ source('raw', 'aq_index') }}
