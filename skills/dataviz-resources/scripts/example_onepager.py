"""Example one-page visualizations built with onepager.py.

Both pages use synthetic data and say so in the source line. Run:

    python example_onepager.py OUTPUT_DIR

It writes demo_modern.* and demo_ntia.* (PNG, PDF, SVG, metadata) to OUTPUT_DIR.
Copy a page function as a starting point and replace the synthetic data.
"""

import sys
from pathlib import Path

import numpy as np

import recipes
from onepager import OnePager


def demo_modern(out: Path) -> None:
    rng = np.random.default_rng(7)
    years = np.arange(2019, 2027)
    base = {"Region A": 100, "Region B": 100, "Region C": 100, "Region D": 100}
    drift = {"Region A": 0.02, "Region B": 0.015, "Region C": 0.085, "Region D": 0.0}
    series = {
        k: v * np.cumprod(1 + drift[k] + rng.normal(0, 0.012, len(years)))
        for k, v in base.items()
    }

    page = OnePager(
        headline="Region C kept growing while the other three regions flattened",
        subhead="Index of annual activity, 2019 = 100, four regions",
        source="Source: Synthetic data for layout demonstration only.",
        kicker="Layout demo",
        footer_right="Preliminary",
        theme="modern",
        layout="kpi3-hero-bottom2",
        margin_right=0.85,
        alt=("Line chart of an activity index for four regions from 2019 to 2026. "
             "Region C rises fastest; the other three stay near flat. "
             "A bar chart ranks the regions, and a curve shows the share of sites over a limit."),
    )

    page.kpi(0, "+68%", "Region C growth since 2019", accent=True)
    page.kpi(1, "3 of 4", "Regions near flat", sub="Growth under 15% in seven years")
    page.kpi(2, "2.1×", "Region C vs. next fastest")

    ax = page.panel(3, title="Region C pulls away after 2021")
    page.lines(ax, years, series, highlight="Region C", fmt="{:.0f}")
    ax.set_xticks(years)
    page.note(ax, "Growth accelerates", xy=(2022, series["Region C"][3]),
              xytext=(2019.3, series["Region C"][5]), coords="data")

    ax = page.panel(4, title="Index in 2026")
    page.bars(ax, list(series), [v[-1] for v in series.values()], highlight="Region C",
              fmt="{:.0f}")

    ax = page.panel(5, title="Share of sites over the limit", grid="y")
    levels = rng.lognormal(mean=0.0, sigma=0.6, size=400)
    recipes.cdf_exceedance(page, ax, levels, threshold=1.5, limit_label="Limit")
    ax.set_xlabel("Measured level (relative units)", fontsize=page.theme.tick_pt, labelpad=6)

    page.save(str(out / "demo_modern"))


def demo_ntia(out: Path) -> None:
    n = 220
    gx, gy = np.meshgrid(np.linspace(-10, 10, n), np.linspace(-7, 7, n))
    field = (
        32 * np.exp(-((gx + 2) ** 2 / 28 + gy ** 2 / 14))
        + 14 * np.exp(-((gx - 5) ** 2 / 10 + (gy + 2) ** 2 / 8))
    )
    # Top edge of the 20-unit contour at x = -2, for the annotation leader line.
    col = int(np.argmin(np.abs(gx[0] + 2)))
    contour_top = float(gy[:, col][field[:, col] >= 20].max())

    page = OnePager(
        headline="The protected area is smaller than the full coordination zone",
        subhead="Synthetic signal level over a 20 by 14 unit area, relative units",
        source="Source: Synthetic data for layout demonstration only.",
        footer_right="Preliminary",
        theme="ntia",
        layout="hero-bottom3",
        alt=("Heat map of a synthetic signal level. A contour marks where the level reaches "
             "the threshold. Three small charts below compare zones, sites, and scenarios."),
    )

    ax = page.panel(0, title="Signal level and the 20-unit threshold", grid=None)
    recipes.coverage_heatmap(page, ax, gx[0], gy[:, 0], field, threshold=20, vmin=0, vmax=32,
                             cbar_label="Signal level", cbar_ticks=[0, 15, 30])
    page.note(ax, "Threshold: 20 units", xy=(-2, contour_top), xytext=(-9.5, 5.6),
              coords="data", wrap=0)

    ax = page.panel(1, title="Area over threshold")
    page.bars(ax, ["Zone A", "Zone B", "Zone C"], [38, 21, 9], highlight="Zone A",
              fmt="{:.0f} sq units")

    ax = page.panel(2, title="Sites affected")
    page.bars(ax, ["Mon", "Tue", "Wed", "Thu"], [12, 18, 9, 15], highlight="Tue",
              horizontal=False, sort=False)

    ax = page.panel(3, title="Level by scenario")
    scen = {"Base": [12, 15, 21, 26], "Low": [10, 12, 15, 18], "High": [14, 20, 29, 37]}
    page.lines(ax, np.arange(4), scen, highlight="High")
    ax.set_xticks(np.arange(4), labels=["Q1", "Q2", "Q3", "Q4"])
    page.ref_line(ax, 20, axis="y", text="Threshold")

    page.save(str(out / "demo_ntia"))


if __name__ == "__main__":
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd()
    target.mkdir(parents=True, exist_ok=True)
    demo_modern(target)
    demo_ntia(target)
