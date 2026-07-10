from pathlib import Path

import duckdb

from . import config

# Explicit column schemas for each raw table, keyed by the exact GIOS JSON field
# name. DuckDB's read_json_auto infers types from sample data, which breaks in
# two ways this API actually hits: an empty JSON array collapses to a single
# generic "json" column, and a batch where every row for a field is null gets
# inferred as JSON instead of the field's real type (e.g. when no Warsaw
# station has a computed AQ index yet). Pinning the schema avoids both.
RAW_TABLE_SCHEMAS: dict[str, dict[str, str]] = {
    "stations": {
        "Identyfikator stacji": "BIGINT",
        "Kod stacji": "VARCHAR",
        "Nazwa stacji": "VARCHAR",
        "WGS84 φ N": "VARCHAR",
        "WGS84 λ E": "VARCHAR",
        "Identyfikator miasta": "BIGINT",
        "Nazwa miasta": "VARCHAR",
        "Gmina": "VARCHAR",
        "Powiat": "VARCHAR",
        "Województwo": "VARCHAR",
        "Ulica": "VARCHAR",
    },
    "sensors": {
        "Identyfikator stanowiska": "BIGINT",
        "Identyfikator stacji": "BIGINT",
        "Wskaźnik": "VARCHAR",
        "Wskaźnik - wzór": "VARCHAR",
        "Wskaźnik - kod": "VARCHAR",
        "Id wskaźnika": "BIGINT",
    },
    "measurements": {
        "Kod stanowiska": "VARCHAR",
        "Data": "TIMESTAMP",
        "Wartość": "DOUBLE",
        "Identyfikator stanowiska": "BIGINT",
    },
    "aq_index": {
        "Identyfikator stacji pomiarowej": "BIGINT",
        "Data wykonania obliczeń indeksu": "TIMESTAMP",
        "Wartość indeksu": "INTEGER",
        "Nazwa kategorii indeksu": "VARCHAR",
        "Status indeksu ogólnego dla stacji pomiarowej": "BOOLEAN",
        "Kod zanieczyszczenia krytycznego": "VARCHAR",
        "station_id_requested": "BIGINT",
    },
}


def _columns_literal(schema: dict[str, str]) -> str:
    fields = ", ".join(f"'{name}': '{sql_type}'" for name, sql_type in schema.items())
    return "{" + fields + "}"


def latest_run_dir() -> Path:
    run_dirs = sorted(p for p in config.RAW_DATA_DIR.iterdir() if p.is_dir())
    if not run_dirs:
        raise FileNotFoundError(f"No landed snapshots found under {config.RAW_DATA_DIR}")
    return run_dirs[-1]


def load_snapshot(run_dir: Path) -> None:
    """Load a landed raw JSON snapshot into DuckDB, replacing the raw tables.

    Each run reflects the current state of the Warsaw monitoring network, so
    raw tables are replaced wholesale rather than appended to; the timestamped
    JSON files under data/raw/ are the audit trail of past snapshots.
    """
    con = duckdb.connect(str(config.DUCKDB_PATH))
    con.execute("CREATE SCHEMA IF NOT EXISTS raw")
    try:
        for table, schema in RAW_TABLE_SCHEMAS.items():
            path = run_dir / f"{table}.json"
            columns_literal = _columns_literal(schema)
            con.execute(
                f"CREATE OR REPLACE TABLE raw.{table} AS "
                f"SELECT *, now() AS loaded_at FROM "
                f"read_json(?, columns = {columns_literal}, format = 'array')",
                [str(path)],
            )
    finally:
        con.close()


def load_latest_snapshot() -> None:
    load_snapshot(latest_run_dir())
