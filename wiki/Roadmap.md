# Roadmap

The live board is in the repository **Projects** tab. Items move through three
statuses: **Todo**, **In Progress** and **Done**.

## Done

- PostgreSQL and Neon storage, with Alembic-generated DDL.
- Scheduled market sync through GitHub Actions.
- Fund performance at every premium date, with GESAV excluded.
- Dashboard cache control and graceful error handling.

## In progress

- Merge the static demo branch into `public`.
- Enable GitHub Pages and run the first build.
- Publish this wiki from the `wiki/` directory in the repository.

## Next

- Rotate the Neon password and update the local and CI secrets.
- Verify the daily series against the stored snapshot after the first scheduled
  run on the public branch.
- Add screenshots of the dashboard to the README once the demo is live.
