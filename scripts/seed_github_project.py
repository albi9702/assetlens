"""Create the labels, issues and GitHub Project board for assetlens.

The script uses the GitHub CLI, so authenticate first::

    gh auth login
    gh auth refresh -s project
    gh auth setup-git

Then run it from the repository root::

    uv run python scripts/seed_github_project.py

It is idempotent: issues are matched by title, project items are reused, and
status values are updated in place.
"""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
from dataclasses import dataclass
from typing import Any

OWNER = "albi9702"
REPO = "assetlens"
PROJECT_TITLE = "assetlens roadmap"
REPO_SLUG = f"{OWNER}/{REPO}"
COMMIT_URL = f"https://github.com/{REPO_SLUG}/commit"


@dataclass(frozen=True, slots=True)
class Label:
    """One repository label."""

    name: str
    color: str
    description: str


@dataclass(frozen=True, slots=True)
class Issue:
    """One issue to create or update."""

    title: str
    body: str
    labels: tuple[str, ...]
    status: str


LABELS = (
    Label("area: data", "1D76DB", "Prices, storage and policy calculations"),
    Label("area: dashboard", "0E8A16", "API responses and the web dashboard"),
    Label("area: infrastructure", "5319E7", "CI, deployment and database hosting"),
    Label("area: documentation", "FBCA04", "README, docs and wiki"),
    Label("area: security", "B60205", "Secrets, access and data exposure"),
)

ISSUES = (
    Issue(
        title="Add PostgreSQL and Neon support",
        body=(
            "Add PostgreSQL support next to SQLite and move the scheduled sync "
            "to Neon.\n\n"
            f"- `db: add PostgreSQL and Neon support` ([6b7a5bf]({COMMIT_URL}/6b7a5bf))\n"
            f"- `build: generate the PostgreSQL schema from Alembic` "
            f"([e3a3dad]({COMMIT_URL}/e3a3dad))\n"
            f"- `ci: sync the scheduled jobs with Neon` "
            f"([a462025]({COMMIT_URL}/a462025))\n"
            f"- `docs: describe the Neon deployment and schema workflow` "
            f"([857b72b]({COMMIT_URL}/857b72b))\n\n"
            "The Alembic migrations stay authoritative; `sql/assetlens_schema.sql` "
            "is generated for review. One Neon project (`assets`) hosts the "
            "`assetlens` and `spese` databases. See `docs/neon.md`."
        ),
        labels=("area: infrastructure", "area: data"),
        status="Done",
    ),
    Issue(
        title="Compare fund NAVs at every premium date",
        body=(
            "Compare each unit-linked fund's NAV at every premium date with the "
            "latest stored NAV.\n\n"
            f"- `api: compare fund NAVs at the premium dates` "
            f"([d45fb47]({COMMIT_URL}/d45fb47))\n"
            f"- `dashboard: show fund performance at each premium date` "
            f"([725c721]({COMMIT_URL}/725c721))\n\n"
            "The dashboard renders a grouped bar chart and a heatmap-style table. "
            "GESAV is excluded because it is a separate account with a yearly "
            "return, not a quoted fund. The reference date is the latest stored "
            "observation, not the wall clock."
        ),
        labels=("area: dashboard", "area: data"),
        status="Done",
    ),
    Issue(
        title="Keep dashboard assets fresh and fail gracefully",
        body=(
            "Keep the dashboard correct after a deploy.\n\n"
            "- Static files are served with `Cache-Control: no-cache`.\n"
            "- CSS and JS URLs carry a version query string.\n"
            "- A failing `/policy/fund-performance` call shows an error inside "
            "its card instead of breaking the whole page.\n\n"
            f"Commit: [fccec52]({COMMIT_URL}/fccec52)."
        ),
        labels=("area: dashboard",),
        status="Done",
    ),
    Issue(
        title="Register scheduled workflows on the first push",
        body=(
            "Register the daily and monthly workflows on the first push to the "
            "public branch without running a sync on every commit.\n\n"
            f"Commit: [618a0d6]({COMMIT_URL}/618a0d6)."
        ),
        labels=("area: infrastructure",),
        status="Done",
    ),
    Issue(
        title="Publish a static GitHub Pages demo with synthetic data",
        body=(
            "Build a public demo from the synthetic policy and the real market "
            "NAVs.\n\n"
            f"- `api: share the market range window with the static export` "
            f"([69b5d94]({COMMIT_URL}/69b5d94))\n"
            f"- `web: let the dashboard read a static JSON demo` "
            f"([b999ac4]({COMMIT_URL}/b999ac4))\n"
            f"- `site: build the public demo from the synthetic policy` "
            f"([717122a]({COMMIT_URL}/717122a))\n"
            f"- `ci: publish the static demo to GitHub Pages` "
            f"([c00ae67]({COMMIT_URL}/c00ae67))\n\n"
            "The exporter refuses a `*.local.yaml` policy, so real figures "
            "cannot reach the site. See `docs/hosting.md`."
        ),
        labels=("area: infrastructure", "area: dashboard", "area: documentation"),
        status="In Progress",
    ),
    Issue(
        title="Enable GitHub Pages and deploy the first demo",
        body=(
            "Finish the deployment of the static demo.\n\n"
            "- Merge the feature branch into `public`.\n"
            "- Set **Settings -> Pages -> Source** to **GitHub Actions**.\n"
            "- Confirm the `ASSETLENS_DATABASE_URL` repository secret.\n"
            "- Run **Site - static demo** from the Actions tab.\n\n"
            "The expected URL is <https://albi9702.github.io/assetlens/>."
        ),
        labels=("area: infrastructure",),
        status="Todo",
    ),
    Issue(
        title="Rotate the Neon database password",
        body=(
            "The Neon connection string was shared in a chat transcript. Rotate "
            "the `neondb_owner` password and update every place that stores it.\n\n"
            "- Neon Console -> project `assets` -> branch `main` -> Roles -> "
            "`neondb_owner`.\n"
            "- Update `.env` locally.\n"
            "- Update `ASSETLENS_DATABASE_URL` and "
            "`ASSETLENS_MIGRATION_DATABASE_URL` in **Settings -> Secrets and "
            "variables -> Actions**.\n\n"
            "Never paste the new URL into an issue, a wiki page or a commit."
        ),
        labels=("area: security", "area: infrastructure"),
        status="Todo",
    ),
    Issue(
        title="Publish the project wiki",
        body=(
            "Publish a small project wiki that explains what was built and how "
            "the pieces fit together.\n\n"
            "The Markdown sources live in `wiki/`; `scripts/publish_wiki.sh` "
            "copies them to the wiki git repository. The first page has to be "
            "created once from the web interface to initialise the wiki "
            "repository."
        ),
        labels=("area: documentation",),
        status="In Progress",
    ),
)


def note(message: str) -> None:
    """Write one informational line to standard output."""

    sys.stdout.write(f"{message}\n")


def warn(message: str) -> None:
    """Write one warning line to standard error."""

    sys.stderr.write(f"{message}\n")


def gh(*args: str, check: bool = True) -> str:
    """Run the GitHub CLI and return its standard output."""

    result = subprocess.run(
        ["gh", *args],
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode != 0 and check:
        message = result.stderr.strip() or result.stdout.strip()
        if "scope" in message and "project" in message:
            message += "\nRun: gh auth refresh -s project"
        raise SystemExit(f"gh {' '.join(args)} failed: {message}")
    return result.stdout


def gh_json(*args: str) -> Any:
    """Run the GitHub CLI and decode its JSON output."""

    return json.loads(gh(*args))


def ensure_gh() -> None:
    """Fail early when the GitHub CLI is missing or unauthenticated."""

    if shutil.which("gh") is None:
        raise SystemExit(
            "GitHub CLI not found. Install gh, then run `gh auth login` and "
            "`gh auth refresh -s project`."
        )
    auth = subprocess.run(
        ["gh", "auth", "status"],
        capture_output=True,
        text=True,
        check=False,
    )
    if auth.returncode != 0:
        raise SystemExit(
            "GitHub CLI is not authenticated. Run `gh auth login` and "
            "`gh auth refresh -s project` first."
        )


def ensure_labels() -> None:
    """Create or update every label used by the backlog."""

    for label in LABELS:
        gh(
            "label",
            "create",
            label.name,
            "--repo",
            REPO_SLUG,
            "--color",
            label.color,
            "--description",
            label.description,
            "--force",
        )
    note(f"labels: {len(LABELS)} ready")


def list_issues() -> dict[str, dict[str, Any]]:
    """Return the existing issues keyed by title."""

    payload = gh_json(
        "issue",
        "list",
        "--repo",
        REPO_SLUG,
        "--state",
        "all",
        "--limit",
        "500",
        "--json",
        "number,title,state,url",
    )
    return {str(issue["title"]): issue for issue in payload}


def ensure_issue(spec: Issue, existing: dict[str, dict[str, Any]]) -> tuple[str, str]:
    """Create the issue when missing and align its open/closed state."""

    issue = existing.get(spec.title)
    if issue is None:
        args = ["issue", "create", "--repo", REPO_SLUG, "--title", spec.title, "--body", spec.body]
        for label in spec.labels:
            args.extend(["--label", label])
        output = gh(*args)
        url = output.strip().splitlines()[-1]
        issue = {"number": int(url.rsplit("/", 1)[-1]), "state": "OPEN", "url": url}
        existing[spec.title] = issue
        note(f"issue #{issue['number']} created: {spec.title}")
    else:
        note(f"issue #{issue['number']} reused: {spec.title}")

    url = str(issue["url"])
    state = str(issue["state"]).upper()
    if spec.status == "Done" and state != "CLOSED":
        gh("issue", "close", url, "--reason", "completed")
    elif spec.status != "Done" and state != "OPEN":
        gh("issue", "reopen", url)
    return url, spec.status


def ensure_project() -> dict[str, Any]:
    """Return the project, creating it when it does not exist."""

    payload = gh_json(
        "project",
        "list",
        "--owner",
        OWNER,
        "--limit",
        "100",
        "--format",
        "json",
    )
    for project in payload["projects"]:
        if project.get("title") == PROJECT_TITLE:
            note(f"project #{project['number']} reused: {PROJECT_TITLE}")
            return project

    project = gh_json(
        "project",
        "create",
        "--owner",
        OWNER,
        "--title",
        PROJECT_TITLE,
        "--format",
        "json",
    )
    note(f"project #{project['number']} created: {PROJECT_TITLE}")
    return project


def link_project(project_id: str) -> None:
    """Link the project to the repository, ignoring an existing link."""

    repo_id = gh("api", f"repos/{REPO_SLUG}", "--jq", ".node_id").strip()
    mutation = (
        "mutation($project:ID!,$repo:ID!){"
        "linkProjectV2ToRepository(input:{projectV2Id:$project,repositoryId:$repo})"
        "{repository{id}}}"
    )
    result = subprocess.run(
        [
            "gh",
            "api",
            "graphql",
            "-f",
            f"query={mutation}",
            "-f",
            f"project={project_id}",
            "-f",
            f"repo={repo_id}",
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode == 0:
        note("project linked to the repository")
    elif "already" in result.stderr.lower():
        note("project already linked to the repository")
    else:
        warn(f"warning: could not link the project to the repository: {result.stderr.strip()}")


def ensure_status_field(project_number: int) -> dict[str, Any]:
    """Return the Status field, creating it when the template omitted it."""

    def list_fields() -> list[dict[str, Any]]:
        payload = gh_json(
            "project",
            "field-list",
            str(project_number),
            "--owner",
            OWNER,
            "--format",
            "json",
        )
        return list(payload["fields"])

    fields = list_fields()
    for field in fields:
        if field.get("name") == "Status":
            return field

    gh(
        "project",
        "field-create",
        str(project_number),
        "--owner",
        OWNER,
        "--name",
        "Status",
        "--data-type",
        "SINGLE_SELECT",
        "--single-select-options",
        "Todo,In Progress,Done",
    )
    for field in list_fields():
        if field.get("name") == "Status":
            return field
    raise SystemExit("could not create the Status field")


def project_items(project_number: int) -> dict[str, dict[str, Any]]:
    """Return the project items keyed by content URL."""

    payload = gh_json(
        "project",
        "item-list",
        str(project_number),
        "--owner",
        OWNER,
        "--limit",
        "500",
        "--format",
        "json",
    )
    items = payload["items"]
    return {
        str(item["content"]["url"]): item
        for item in items
        if item.get("content") and item["content"].get("url")
    }


def add_items(project: dict[str, Any], issues: list[tuple[str, str]]) -> None:
    """Add the issues to the board and set their Status values."""

    project_number = int(project["number"])
    project_id = str(project["id"])
    status_field = ensure_status_field(project_number)
    options = {str(option["name"]): str(option["id"]) for option in status_field["options"]}
    existing = project_items(project_number)

    for url, status in issues:
        item = existing.get(url)
        if item is None:
            item = gh_json(
                "project",
                "item-add",
                str(project_number),
                "--owner",
                OWNER,
                "--url",
                url,
                "--format",
                "json",
            )
            note(f"board item added: {url}")
        option_id = options.get(status)
        if option_id is None:
            warn(f"warning: no Status option named {status!r}")
            continue
        gh(
            "project",
            "item-edit",
            "--project-id",
            project_id,
            "--id",
            str(item["id"]),
            "--field-id",
            str(status_field["id"]),
            "--single-select-option-id",
            option_id,
        )


def main() -> None:
    """Create everything and print the resulting URLs."""

    ensure_gh()
    ensure_labels()
    existing = list_issues()
    issues = [ensure_issue(spec, existing) for spec in ISSUES]
    project = ensure_project()
    link_project(str(project["id"]))
    add_items(project, issues)
    note("")
    note(f"project: {project.get('url', PROJECT_TITLE)}")
    note(f"issues:  https://github.com/{REPO_SLUG}/issues")
    note(f"wiki:    https://github.com/{REPO_SLUG}/wiki")


if __name__ == "__main__":
    main()
