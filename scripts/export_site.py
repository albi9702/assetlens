"""Export the synthetic GitHub Pages demo.

The policy file defaults to ``config/policy.yaml`` on purpose: the public site
must never read ``config/policy.local.yaml``. Market prices are read from the
configured database with a read-only repository.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from assetlens.config import Settings, load_policy, project_root
from assetlens.db.engine import create_db_engine
from assetlens.db.repository import Repository
from assetlens.static_site import export_static_site


def _parse_args() -> argparse.Namespace:
    root = project_root()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output",
        type=Path,
        default=root / "site",
        help="Output directory (default: <repo>/site).",
    )
    parser.add_argument(
        "--policy",
        type=Path,
        default=root / "config" / "policy.yaml",
        help="Synthetic policy file (default: config/policy.yaml).",
    )
    parser.add_argument(
        "--web",
        type=Path,
        default=root / "src" / "assetlens" / "web",
        help="Dashboard source directory (default: src/assetlens/web).",
    )
    return parser.parse_args()


def main() -> None:
    args = _parse_args()
    policy_path = args.policy.expanduser().resolve()
    if policy_path.name.endswith(".local.yaml"):
        sys.stderr.write(
            "Refusing to export a private policy file; use config/policy.yaml "
            "or another synthetic file.\n"
        )
        raise SystemExit(2)

    settings = Settings()
    engine = create_db_engine(settings.resolved_database_url)
    try:
        repository = Repository(engine)
        policy = load_policy(policy_path)
        result = export_static_site(
            repository=repository,
            policy=policy,
            output_dir=args.output.expanduser().resolve(),
            web_dir=args.web.expanduser().resolve(),
        )
    finally:
        engine.dispose()

    sys.stdout.write(
        f"Static demo: {result.files} files, {result.snapshots} snapshot, "
        f"{result.funds} funds, reference {result.reference_date}.\n"
        f"Policy (synthetic): {policy_path}\n"
        f"Output: {result.output_dir}\n"
    )


if __name__ == "__main__":
    main()
