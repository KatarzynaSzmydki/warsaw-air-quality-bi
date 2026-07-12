# warsaw-air-quality-bi

A small BI pipeline for Warsaw air quality data: Python ingestion from the [GIOS](https://powietrze.gios.gov.pl/) public API, transformation with dbt on DuckDB, and a Power BI dashboard on top.

Secondary goal: practicing an AI-assisted dev workflow — multi-agent development, automated PRs, and code review as a real merge gate rather than a formality.

## Stack

- **Ingestion** (`/ingestion`) — Python package that pulls station/sensor/measurement data from the GIOS API and lands it raw.
- **Transformation** (`/dbt`) — dbt project (staging → marts) targeting a local **DuckDB** file, no server required.
- **BI** (`/visualisation`) — Power BI report (PBIP format) connected to the DuckDB mart layer.
- **CI** (`.github/workflows`) — lint, pytest, and `dbt build`/`dbt test` on every PR.

## Workflow

No direct commits to `main`. Every change goes through a feature branch + PR, gated by CI and a `code-reviewer` subagent pass.
