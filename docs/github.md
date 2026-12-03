# GitHub project and wiki

Two GitHub features complement the code:

- **Issues and Projects** track work from idea to Done.
- **Wiki** tells the project story and explains the design.

Everything here is written in English. The dashboard UI stays in Italian
because it is for the policy holder.

## One-time authentication

The helper scripts use the GitHub CLI:

```bash
gh auth login
gh auth refresh -s project
gh auth setup-git
```

`gh auth login` is enough for git push; the `project` scope is required to
create and edit GitHub Projects (v2); `gh auth setup-git` configures the
credential helper so the wiki repository can be cloned and pushed.

## Seed the labels, issues and board

```bash
uv run python scripts/seed_github_project.py
```

The script is idempotent. It:

1. creates or updates the `area:*` labels;
2. creates the issues listed in the script, reusing existing titles;
3. closes the past issues and leaves current work open;
4. creates the `assetlens roadmap` project, links it to the repository and
   adds every issue with the right Status (`Todo`, `In Progress`, `Done`).

Run it again after editing the issue list: existing items keep their number and
new ones are added.

## Project layout

The board groups the issues by Status. The default board view is enough; the
same items are visible from the repository **Projects** tab.

| Status | Meaning |
| --- | --- |
| Todo | Agreed but not started. |
| In Progress | Someone is working on it now. |
| Done | Merged or otherwise completed. |

## Publish the wiki

The source pages live in `wiki/` and are versioned with the code. GitHub wikis
are a separate git repository, so the first page must be created once from the
web interface:

1. open <https://github.com/albi9702/assetlens/wiki>;
2. choose **Create the first page**, enter any title and save.

Then publish the local pages:

```bash
./scripts/publish_wiki.sh
```

The script clones `assetlens.wiki.git`, replaces its pages with `wiki/*.md`,
commits and pushes. Re-run it after editing the Markdown in `wiki/`.

The wiki is public, like the repository. Never add real policy figures,
connection strings or personal data.
