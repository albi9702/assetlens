# Architecture

assetlens is intentionally small: a CLI writes to a database, a read-only API
reads it, and a static page draws the charts.

## Components

| Layer | Location | Responsibility |
| --- | --- | --- |
| CLI | `src/assetlens/cli.py` | `init-db`, `sync`, `policy compute`, `api`, exports. |
| Providers | `src/assetlens/providers/` | Download NAV and return series. |
| Repository | `src/assetlens/db/repository.py` | Idempotent reads and writes; returns Polars frames. |
| Services | `src/assetlens/services/` | Pure policy and market calculations. |
| API | `src/assetlens/api/` | Read-only FastAPI routes and schemas. |
| Dashboard | `src/assetlens/web/` | Plain ES2020 plus vendored Chart.js; no build step. |
| Static export | `src/assetlens/static_site.py` | Writes the demo JSON from synthetic policy and market data. |
| Automation | `.github/workflows/` | Daily and monthly sync, CI, Pages deploy. |

## Data flow

```text
provider -> sync -> prices table
policy.yaml -> policy compute -> policy_snapshots table
                                      |
prices + snapshot -> services -> FastAPI -> dashboard
                                      |
                     static export -> JSON -> GitHub Pages
```

Prices are keyed by `(instrument_id, price_date)` and upserted, so a repeated
sync is safe. Policy snapshots are stored separately and are never written by
the scheduled jobs.

## API

| Endpoint | Purpose |
| --- | --- |
| `/health` | Row counts and basic status. |
| `/instruments` | Watchlist and stored ranges. |
| `/prices/{symbol}` | Raw observations for one instrument. |
| `/policy/snapshots` | Stored snapshots, oldest first. |
| `/policy/analysis` | Latest snapshot plus premium attribution. |
| `/policy/daily` | Daily reconstruction from stored prices. |
| `/policy/fund-performance` | Fund NAVs at premium dates versus the latest. |
| `/market/history` | Raw fund NAVs and GESAV return. |

## Static demo

`scripts/export_site.py` builds `site/` from `config/policy.yaml` and the market
series in the database. It rewrites `config.js` with
`ASSETLENS_STATIC = true`; the dashboard then maps API paths to files under
`data/`. The generated directory is a Pages artifact and is never committed.
