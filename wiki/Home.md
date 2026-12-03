# assetlens

assetlens is a small, read-only analytics stack for one Italian life-insurance
policy. It downloads fund NAVs, stores the history in SQLite or PostgreSQL, and
turns a YAML policy file into charts.

## What it shows

- the premiums paid and the value attributed to each one;
- gross value, substitute tax and net value;
- a day-by-day reconstruction of the policy from stored prices;
- the NAV of every unit-linked fund at each premium date, compared with the
  latest NAV.

## Public demo

The GitHub Pages site is a **static demo**: premiums, amounts and holdings are
synthetic, while the fund NAVs are real market data. It is built from
`config/policy.yaml` and never reads `config/policy.local.yaml`.

- Demo: <https://albi9702.github.io/assetlens/>
- Source: <https://github.com/albi9702/assetlens>
- Board: <https://github.com/albi9702/assetlens/projects>

The demo is live. The workflow rebuilds it every day at 06:17 UTC, after the
04:17 UTC market sync. The reference date is the latest stored NAV, not the
calendar date.

## Wiki pages

- [Project history](Project-history) — what has been built, milestone by milestone.
- [Architecture](Architecture) — components, data flow and endpoints.
- [Data and privacy](Data-and-privacy) — what is public, what stays local, how secrets work.
- [Roadmap](Roadmap) — current work and next steps.
