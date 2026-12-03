"""Tests for the synthetic GitHub Pages export."""

from __future__ import annotations

import json
from datetime import date
from pathlib import Path

import polars as pl

from assetlens.config import (
    HoldingConfig,
    InstrumentConfig,
    PolicyConfig,
    PremiumConfig,
    project_root,
)
from assetlens.db.repository import Repository
from assetlens.static_site import export_static_site


def _seed_demo(repository: Repository, watchlist) -> None:
    fund_id = repository.upsert_instrument(watchlist.instruments[0])
    repository.upsert_prices(
        fund_id,
        pl.DataFrame(
            {
                "price_date": [
                    date(2024, 1, 2),
                    date(2024, 1, 3),
                    date(2024, 1, 4),
                    date(2024, 1, 5),
                ],
                "value": [10.0, 10.1, 10.2, 10.3],
            },
            schema={"price_date": pl.Date, "value": pl.Float64},
        ),
        source="test",
    )

    gesav_id = repository.upsert_instrument(
        InstrumentConfig(
            provider="generali",
            symbol="GESAV",
            name="GESAV - Gestione Separata",
            asset_class="separate_account",
            frequency="monthly",
            value_type="return_pct",
            currency="EUR",
        )
    )
    repository.upsert_prices(
        gesav_id,
        pl.DataFrame(
            {
                "price_date": [
                    date(2024, 1, 2),
                    date(2024, 1, 3),
                    date(2024, 1, 4),
                    date(2024, 1, 5),
                ],
                "value": [2.0, 2.0, 2.0, 2.0],
            },
            schema={"price_date": pl.Date, "value": pl.Float64},
        ),
        source="test",
        value_type="return_pct",
    )


def _demo_policy() -> PolicyConfig:
    return PolicyConfig(
        as_of=date(2024, 1, 5),
        currency="EUR",
        tax_rate=0.20,
        premiums=[
            PremiumConfig(paid_on=date(2024, 1, 2), amount=1000.0),
            PremiumConfig(paid_on=date(2024, 1, 4), amount=1000.0),
        ],
        holdings=[
            HoldingConfig(name="GESAV", value=1500.0),
            HoldingConfig(
                name="Generali Tutela del Clima",
                quote=100.0,
                nav=10.0,
                value=700.0,
            ),
        ],
    )


def test_export_builds_static_files_from_synthetic_policy(
    tmp_path: Path, repository: Repository, watchlist
) -> None:
    _seed_demo(repository, watchlist)
    output = tmp_path / "site"

    result = export_static_site(
        repository=repository,
        policy=_demo_policy(),
        output_dir=output,
        web_dir=project_root() / "src" / "assetlens" / "web",
    )

    assert result.reference_date == date(2024, 1, 5)
    assert result.snapshots == 1
    assert result.funds == 1
    assert (output / "index.html").is_file()
    assert (output / ".nojekyll").is_file()
    assert "ASSETLENS_STATIC = true" in (output / "config.js").read_text(encoding="utf-8")
    assert 'ASSETLENS_REFERENCE_DATE = "2024-01-05"' in (output / "config.js").read_text(
        encoding="utf-8"
    )

    analysis = json.loads(
        (output / "data" / "policy" / "analysis" / "latest.json").read_text(encoding="utf-8")
    )
    assert analysis["snapshot"]["total_premiums"] == 2000.0
    assert [item["paid_on"] for item in analysis["snapshot"]["premiums"]] == [
        "2024-01-02",
        "2024-01-04",
    ]
    assert analysis["snapshot"]["holdings"][0]["name"] == "GESAV"

    fund_report = json.loads(
        (output / "data" / "policy" / "fund-performance.json").read_text(encoding="utf-8")
    )
    assert [fund["symbol"] for fund in fund_report["funds"]] == ["GI_GEN_TUTELA_CLIMA"]
    assert fund_report["funds"][0]["comparisons"][0]["paid_on"] == "2024-01-02"

    market = json.loads(
        (output / "data" / "market" / "history" / "premiums.json").read_text(encoding="utf-8")
    )
    assert market["premium_dates"] == ["2024-01-02", "2024-01-04"]

    daily_names = {path.name for path in (output / "data" / "policy" / "daily").glob("*.json")}
    assert daily_names == {
        "2023-01-05.json",
        "2023-10-07.json",
        "2024-01-02.json",
        "2024-01-05.json",
    }

    # The export is read-only: the synthetic policy is never stored in the DB.
    assert repository.list_policy_snapshots().is_empty()
