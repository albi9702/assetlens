"""Market-history window helpers shared by the API and the static export."""

from __future__ import annotations

from collections.abc import Sequence
from datetime import date, timedelta
from typing import Literal

MarketRange = Literal["1y", "6m", "3m", "ytd", "premiums", "all"]

MARKET_RANGES: tuple[MarketRange, ...] = ("1y", "6m", "3m", "ytd", "premiums", "all")


def range_filter(
    period: MarketRange,
    reference: date,
    premium_dates: Sequence[date],
) -> tuple[date | None, set[tuple[int, int]] | None]:
    """Return the start date or the premium months selected by ``period``."""

    if period == "1y":
        return reference - timedelta(days=365), None
    if period == "6m":
        return reference - timedelta(days=183), None
    if period == "3m":
        return reference - timedelta(days=91), None
    if period == "ytd":
        return date(reference.year, 1, 1), None
    if period == "premiums":
        return None, {(day.year, day.month) for day in premium_dates}
    return None, None
