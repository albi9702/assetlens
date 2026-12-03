# Project history

The project started as a local price collector and grew into a read-only
dashboard with a public static demo. Each milestone below corresponds to a
closed issue on the project board.

## 2026-11 — PostgreSQL and Neon

- Added PostgreSQL support alongside SQLite.
- Alembic migrations remain the source of truth; `make db-sql` renders the
  PostgreSQL DDL into `sql/assetlens_schema.sql`.
- The scheduled GitHub Actions jobs now write to Neon through repository
  secrets.
- Documented the layout: one Neon project (`assets`) with two databases,
  `assetlens` and `spese`.

Commits: `6b7a5bf`, `e3a3dad`, `a462025`, `857b72b`.

## 2026-11 — Fund performance at premium dates

- Added a pure comparison service and the `/policy/fund-performance` endpoint.
- The dashboard shows a grouped bar chart and a heatmap-style table with the
  NAV at each premium date, the latest NAV and the percentage change.
- GESAV is excluded: it is a separate account with a yearly return, not a
  quoted fund.

Commits: `d45fb47`, `725c721`.

## 2026-11 — Dashboard resilience

- Static files are served with `Cache-Control: no-cache` and versioned URLs, so
  a deploy is visible immediately.
- A failing fund-performance call degrades inside its card instead of breaking
  the whole page.

Commit: `fccec52`.

## 2026-11 — Scheduled workflows

- Registered the daily and monthly workflows on the first push to the public
  branch, without running a sync on every commit.

Commit: `618a0d6`.

## 2026-12 — Static demo on GitHub Pages

- Added a runtime switch (`config.js`) that lets the same dashboard read JSON
  files instead of the API.
- Wrote an exporter that combines the synthetic policy with real market NAVs.
- Added the Pages workflow, which rebuilds the demo after the daily sync.

Commits: `69b5d94`, `b999ac4`, `717122a`, `c00ae67`.

The demo is live at <https://albi9702.github.io/assetlens/> and is rebuilt
every day at 06:17 UTC after the market sync.
