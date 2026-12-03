# Data and privacy

The repository is public. It must never contain real policy figures,
credentials or personal data.

## Policy files

| File | Committed | Content |
| --- | --- | --- |
| `config/policy.yaml` | Yes | Synthetic example: round premiums and holdings. |
| `config/policy.local.yaml` | No, gitignored | The real policy. |
| `.env` | No, gitignored | Database URLs and local settings. |

`ASSETLENS_POLICY_FILE` points the CLI at the real file on the local machine.
The static exporter refuses any path ending in `.local.yaml`, so a public build
cannot pick up real values by mistake.

## Database

Neon hosts one project (`assets`) with two databases:

- `assetlens` — prices, instruments and policy snapshots;
- `spese` — the separate expense tracker.

Migrations use the direct connection; the application uses the pooled
connection (the host with `-pooler`). Both URLs live only in `.env` and in
GitHub Actions secrets.

## Public demo

The Pages site contains:

- real fund NAVs, which are public market data;
- synthetic premiums, synthetic amounts and synthetic holdings.

The dashboard has no authentication, so anything published is effectively
public. That is why the real policy is never exported.

## Secrets

- Repository secrets: `ASSETLENS_DATABASE_URL` and
  `ASSETLENS_MIGRATION_DATABASE_URL`.
- The URLs include the role and password in the userinfo; there are no separate
  username and password secrets.
- Rotate the Neon role password after any exposure, then update `.env` and both
  secrets. Never paste a connection string into an issue, a wiki page or a
  commit.
