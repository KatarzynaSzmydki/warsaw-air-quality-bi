import os
from pathlib import Path

GIOS_API_BASE = "https://api.gios.gov.pl/pjp-api/v1/rest"
WARSAW_CITY_NAME = "Warszawa"

PAGE_SIZE = 500
REQUEST_TIMEOUT_SECONDS = 30

INGESTION_ROOT = Path(__file__).resolve().parent.parent
REPO_ROOT = INGESTION_ROOT.parent

RAW_DATA_DIR = Path(os.environ.get("WARSAW_AQ_RAW_DATA_DIR", INGESTION_ROOT / "data" / "raw"))
DUCKDB_PATH = Path(os.environ.get("WAREHOUSE_DUCKDB_PATH", REPO_ROOT / "warehouse.duckdb"))
