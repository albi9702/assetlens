# Static demo on GitHub Pages

The public demo is a static copy of the dashboard built from the synthetic
`config/policy.yaml` and the market series stored in Neon. GitHub Pages serves
only HTML, CSS, JavaScript and JSON, so the API is not deployed and the
synthetic policy is never written to the database.

The site is public: it contains realistic fund NAVs but fake premiums, fake
holdings and fake euro amounts. Do not point the exporter at
`config/policy.local.yaml`.

## What the workflow does

`.github/workflows/pages.yml` runs:

1. on every push to `public` that touches the dashboard or the exporter;
2. every day at 06:17 UTC, after the 04:17 UTC market sync;
3. manually from the Actions tab.

It builds `site/` with:

```bash
uv run python scripts/export_site.py --output site
```

and publishes that directory with `actions/upload-pages-artifact` and
`actions/deploy-pages`. The generated files are an artifact, not a commit:
`site/` is gitignored.

## One-time setup

1. In the repository, open **Settings → Pages** and set **Source** to
   **GitHub Actions**.
2. Add the repository secret `ASSETLENS_DATABASE_URL` with the pooled Neon URL
   for the `assetlens` database. The exporter only reads market prices, so the
   direct migration URL is not needed.
3. Merge the Pages workflow into `public`, then run **Site - static demo** once
   from the Actions tab.

The site is published at:

```text
https://<owner>.github.io/assetlens/
```

## Local preview

```bash
uv run python scripts/export_site.py --output site
python -m http.server -d site 8000
# open http://127.0.0.1:8000/
```

The exporter reads the database configured by `ASSETLENS_DATABASE_URL` (or the
local SQLite database when it is unset), but it never writes to it. The policy
file defaults to `config/policy.yaml`; the script refuses a filename ending in
`.local.yaml`.

## Updating the demo

- Change the synthetic premiums or holdings in `config/policy.yaml`.
- Change the market watchlist in `config/instruments.yaml` as usual.
- Market data refreshes with the scheduled daily sync; the Pages workflow
  rebuilds the JSON afterwards.
- To force an update, run **Site - static demo** with `workflow_dispatch`.

The reference date shown by the demo is the latest stored market observation,
not the calendar date. The page labels itself as a static demo and does not
claim to show a real policy.
