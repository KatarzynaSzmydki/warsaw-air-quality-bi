import json
import shutil
from pathlib import Path

import duckdb

from warsaw_aq import load

FIXTURE_SNAPSHOT = Path(__file__).parent / "fixtures" / "sample_snapshot"


def _snapshot_with(tmp_path: Path, **overrides: list) -> Path:
    """Copy the fixture snapshot into tmp_path, overriding the given raw files."""
    run_dir = tmp_path / "run"
    shutil.copytree(FIXTURE_SNAPSHOT, run_dir)
    for name, payload in overrides.items():
        (run_dir / f"{name}.json").write_text(json.dumps(payload), encoding="utf-8")
    return run_dir


def test_load_snapshot_populates_raw_tables(tmp_path, monkeypatch):
    db_path = tmp_path / "warehouse.duckdb"
    monkeypatch.setattr(load.config, "DUCKDB_PATH", db_path)

    load.load_snapshot(FIXTURE_SNAPSHOT)

    con = duckdb.connect(str(db_path))
    try:
        assert con.execute("select count(*) from raw.stations").fetchone()[0] == 2
        assert con.execute("select count(*) from raw.sensors").fetchone()[0] == 3
        assert con.execute("select count(*) from raw.measurements").fetchone()[0] == 4
        assert con.execute("select count(*) from raw.aq_index").fetchone()[0] == 2
    finally:
        con.close()


def test_load_snapshot_replaces_previous_data(tmp_path, monkeypatch):
    db_path = tmp_path / "warehouse.duckdb"
    monkeypatch.setattr(load.config, "DUCKDB_PATH", db_path)

    load.load_snapshot(FIXTURE_SNAPSHOT)
    load.load_snapshot(FIXTURE_SNAPSHOT)

    con = duckdb.connect(str(db_path))
    try:
        assert con.execute("select count(*) from raw.stations").fetchone()[0] == 2
    finally:
        con.close()


def test_load_snapshot_handles_empty_measurements(tmp_path, monkeypatch):
    """A run where every sensor is manual-type (no near-real-time data) yields []
    for measurements - the raw table must still get its full, correctly typed
    schema rather than collapsing to a single generic column."""
    db_path = tmp_path / "warehouse.duckdb"
    monkeypatch.setattr(load.config, "DUCKDB_PATH", db_path)
    run_dir = _snapshot_with(tmp_path, measurements=[])

    load.load_snapshot(run_dir)

    con = duckdb.connect(str(db_path))
    try:
        columns = {row[0] for row in con.execute("describe raw.measurements").fetchall()}
        assert columns == {
            "Kod stanowiska",
            "Data",
            "Wartość",
            "Identyfikator stanowiska",
            "loaded_at",
        }
        assert con.execute("select count(*) from raw.measurements").fetchone()[0] == 0
    finally:
        con.close()


def test_load_snapshot_handles_all_null_aq_index(tmp_path, monkeypatch):
    """When no Warsaw station has a computed AQ index yet, every field in the
    snapshot is null - the text/boolean columns must stay their declared type
    instead of drifting to JSON, which would break dbt models expecting VARCHAR."""
    db_path = tmp_path / "warehouse.duckdb"
    monkeypatch.setattr(load.config, "DUCKDB_PATH", db_path)
    all_null_entry = {
        "Identyfikator stacji pomiarowej": None,
        "Data wykonania obliczeń indeksu": None,
        "Wartość indeksu": None,
        "Nazwa kategorii indeksu": None,
        "Status indeksu ogólnego dla stacji pomiarowej": None,
        "Kod zanieczyszczenia krytycznego": None,
        "station_id_requested": 530,
    }
    run_dir = _snapshot_with(tmp_path, aq_index=[all_null_entry])

    load.load_snapshot(run_dir)

    con = duckdb.connect(str(db_path))
    try:
        schema = dict(
            (row[0], row[1]) for row in con.execute("describe raw.aq_index").fetchall()
        )
        assert schema["Nazwa kategorii indeksu"] == "VARCHAR"
        assert schema["Status indeksu ogólnego dla stacji pomiarowej"] == "BOOLEAN"
    finally:
        con.close()


def test_latest_run_dir_picks_most_recent(tmp_path, monkeypatch):
    monkeypatch.setattr(load.config, "RAW_DATA_DIR", tmp_path)
    (tmp_path / "20260101T000000Z").mkdir()
    newest = tmp_path / "20260102T000000Z"
    newest.mkdir()

    assert load.latest_run_dir() == newest
