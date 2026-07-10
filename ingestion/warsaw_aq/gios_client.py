import requests

from . import config

MANUAL_SENSOR_ERROR_CODE = "API-ERR-100003"


class GiosApiError(Exception):
    """Raised for GIOS API error responses other than the known manual-sensor delay."""


def _paginated_get(path: str, list_key: str) -> list[dict]:
    items: list[dict] = []
    page = 0
    while True:
        response = requests.get(
            f"{config.GIOS_API_BASE}{path}",
            params={"page": page, "size": config.PAGE_SIZE},
            timeout=config.REQUEST_TIMEOUT_SECONDS,
        )
        response.raise_for_status()
        payload = response.json()
        items.extend(payload.get(list_key, []))
        page += 1
        if page >= payload.get("totalPages", 1):
            break
    return items


def list_all_stations() -> list[dict]:
    return _paginated_get("/station/findAll", "Lista stacji pomiarowych")


def list_sensors(station_id: int) -> list[dict]:
    return _paginated_get(
        f"/station/sensors/{station_id}",
        "Lista stanowisk pomiarowych dla podanej stacji",
    )


def get_measurements(sensor_id: int) -> list[dict]:
    """Return recent hourly measurements (most recent first) for an automatic sensor.

    Manual sensors (heavy metals, PAHs, etc.) don't report in near-real-time -
    the API answers those with a 400 and error_code API-ERR-100003. That case
    is treated as "no current data" rather than a failure.
    """
    response = requests.get(
        f"{config.GIOS_API_BASE}/data/getData/{sensor_id}",
        params={"page": 0, "size": config.PAGE_SIZE},
        timeout=config.REQUEST_TIMEOUT_SECONDS,
    )
    if response.status_code == 400:
        body = response.json()
        if body.get("error_code") == MANUAL_SENSOR_ERROR_CODE:
            return []
        raise GiosApiError(body)
    response.raise_for_status()
    return response.json().get("Lista danych pomiarowych", [])


def get_aqindex(station_id: int) -> dict:
    response = requests.get(
        f"{config.GIOS_API_BASE}/aqindex/getIndex/{station_id}",
        timeout=config.REQUEST_TIMEOUT_SECONDS,
    )
    response.raise_for_status()
    return response.json().get("AqIndex", {})
