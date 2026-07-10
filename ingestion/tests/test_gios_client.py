from unittest.mock import Mock, patch

import pytest

from warsaw_aq import gios_client


@patch("warsaw_aq.gios_client.requests.get")
def test_list_all_stations_follows_pagination(mock_get):
    mock_get.side_effect = [
        Mock(
            status_code=200,
            json=lambda: {"Lista stacji pomiarowych": [{"Identyfikator stacji": 1}], "totalPages": 2},
            raise_for_status=lambda: None,
        ),
        Mock(
            status_code=200,
            json=lambda: {"Lista stacji pomiarowych": [{"Identyfikator stacji": 2}], "totalPages": 2},
            raise_for_status=lambda: None,
        ),
    ]

    stations = gios_client.list_all_stations()

    assert [s["Identyfikator stacji"] for s in stations] == [1, 2]
    assert mock_get.call_count == 2


@patch("warsaw_aq.gios_client.requests.get")
def test_get_measurements_returns_empty_for_manual_sensor(mock_get):
    mock_get.return_value = Mock(
        status_code=400,
        json=lambda: {"error_code": gios_client.MANUAL_SENSOR_ERROR_CODE},
    )

    assert gios_client.get_measurements(999) == []


@patch("warsaw_aq.gios_client.requests.get")
def test_get_measurements_raises_for_other_errors(mock_get):
    mock_get.return_value = Mock(
        status_code=400,
        json=lambda: {"error_code": "SOME-OTHER-ERROR"},
    )

    with pytest.raises(gios_client.GiosApiError):
        gios_client.get_measurements(999)


@patch("warsaw_aq.gios_client.requests.get")
def test_get_aqindex_unwraps_payload(mock_get):
    mock_get.return_value = Mock(
        status_code=200,
        json=lambda: {"AqIndex": {"Identyfikator stacji pomiarowej": 530}},
        raise_for_status=lambda: None,
    )

    assert gios_client.get_aqindex(530) == {"Identyfikator stacji pomiarowej": 530}
