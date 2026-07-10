import datetime as dt
import json
from pathlib import Path

from . import config, gios_client


def _write_json(path: Path, payload) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")


def land_current_snapshot() -> Path:
    """Fetch the current Warsaw air-quality snapshot from GIOS and write it as raw JSON.

    Returns the run directory the snapshot was written to.
    """
    run_dir = config.RAW_DATA_DIR / dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ")

    stations = [
        station
        for station in gios_client.list_all_stations()
        if station.get("Nazwa miasta") == config.WARSAW_CITY_NAME
    ]

    sensors = []
    measurements = []
    aq_index = []
    for station in stations:
        station_id = station["Identyfikator stacji"]

        station_sensors = gios_client.list_sensors(station_id)
        sensors.extend(station_sensors)

        for sensor in station_sensors:
            sensor_id = sensor["Identyfikator stanowiska"]
            readings = gios_client.get_measurements(sensor_id)
            for reading in readings:
                reading["Identyfikator stanowiska"] = sensor_id
            measurements.extend(readings)

        index = gios_client.get_aqindex(station_id)
        index["station_id_requested"] = station_id
        aq_index.append(index)

    _write_json(run_dir / "stations.json", stations)
    _write_json(run_dir / "sensors.json", sensors)
    _write_json(run_dir / "measurements.json", measurements)
    _write_json(run_dir / "aq_index.json", aq_index)

    return run_dir
