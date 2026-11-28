"""Example page that uses the chart recipes in recipes.py, with synthetic data.

    python example_recipes.py OUTPUT_DIR

Writes demo_recipes.* to OUTPUT_DIR.
"""

import sys
from pathlib import Path

import numpy as np

import recipes
from onepager import OnePager


def demo_recipes(out: Path) -> None:
    rng = np.random.default_rng(3)

    zones = {
        "Zone A": [(0, 0), (6, 0.5), (7, 4), (3.5, 6), (0.5, 4)],
        "Zone B": [(7, 0.5), (12, 1), (12.5, 5), (7.5, 4.2)],
        "Zone C": [(3.8, 6.3), (7.6, 4.6), (11.5, 5.6), (9, 9), (5, 9)],
    }

    page = OnePager(
        headline="Zone A carries most of the risk, and the worst case is far above the median",
        subhead="Synthetic example of zones, exceedance, scenario spread, and monthly trend",
        source="Source: Synthetic data for layout demonstration only.",
        theme="modern",
        layout="hero-bottom3",
        margin_right=0.75,
        alt=("Map of three zones with Zone A highlighted. Three smaller charts show the share of "
             "sites over a limit, the median and spread of three scenarios, and a monthly trend "
             "with a shaded event period."),
    )

    ax = page.panel(0, title="Zone A is the largest of the three zones", grid=None)
    recipes.zones_map(page, ax, zones, highlight="Zone A")

    ax = page.panel(1, title="Share of sites over the limit")
    levels = rng.lognormal(mean=0.0, sigma=0.55, size=500)
    recipes.cdf_exceedance(page, ax, levels, threshold=1.6, limit_label="Limit")

    ax = page.panel(2, title="Spread by scenario", grid="x")
    recipes.range_bars(page, ax, ["Low", "Base", "High"], low=[4, 8, 14], mid=[9, 17, 31],
                       high=[15, 29, 52], highlight="High")

    ax = page.panel(3, title="Monthly level")
    months = np.arange("2024-01", "2026-07", dtype="datetime64[M]")
    n = len(months)
    series = {
        "Site 1": 20 + np.cumsum(rng.normal(0.4, 0.8, n)),
        "Site 2": 18 + np.cumsum(rng.normal(0.1, 0.8, n)),
        "Site 3": 15 + np.cumsum(rng.normal(-0.1, 0.8, n)),
    }
    ax.set_ylim(5, 45)
    recipes.time_series(page, ax, months, series, highlight="Site 1",
                        events=[(np.datetime64("2025-03"), np.datetime64("2025-08"), "Event")])

    page.save(str(out / "demo_recipes"))


if __name__ == "__main__":
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd()
    target.mkdir(parents=True, exist_ok=True)
    demo_recipes(target)
