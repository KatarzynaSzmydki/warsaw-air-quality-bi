# Warsaw Air Quality BI

BI project: Python ingestion of Warsaw air quality data (GIOS public API) → dbt transformation → Power BI dashboard. Secondary goal: practicing an AI-assisted dev workflow (multiagent development, automated PRs, code review as a real gate).

## Stack

- **Ingestion**: Python, hits the GIOS public API, lands raw data.
- **Transformation**: dbt, target warehouse is **DuckDB** (local file, no server).
- **BI**: Power BI, connects to the DuckDB mart layer.

## Structure

- `/ingestion` — Python scripts/package for pulling and landing raw data
- `/dbt` — dbt project (staging → marts)
- `.github/workflows` — CI (lint, pytest, dbt build/test)

## Workflow

- No direct commits to `main`. Every change goes through a feature branch + PR.
- CI (lint + pytest + `dbt build`/`dbt test`) must pass before merge.
- Run a `code-reviewer` subagent pass before opening a PR, in addition to the CI gate — the point of this repo is practicing that review loop, not skipping it for convenience.
