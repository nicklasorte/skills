# Chart recipes

The functions in `scripts/recipes.py` draw common spectrum-analysis charts into a panel made with `page.panel()`. Each one follows the page theme: gray context, one accent, direct labels, no legend.

```python
import sys; sys.path.insert(0, "scripts")   # path to this skill's scripts folder
from onepager import OnePager
import recipes
```

Functions that compute a number return it. Quote the returned value in the headline so the text and the chart can't disagree.

## cdf_exceedance

Use it when the question is "how often does it go over X?" It plots the share of samples above each level and marks a threshold.

```python
ax = page.panel(1, "Share of sites over the limit")
share = recipes.cdf_exceedance(page, ax, samples, threshold=1.5, limit_label="Limit")
```

- Returns the percentage of samples above the threshold.
- The callout text sits at a fixed spot inside the panel (axes fraction 0.45, 0.5). Pass `note=` to change the words.
- The x axis starts at 0 when all samples are non-negative.
- Prefer this to a single worst-case number. A curve shows how much of the distribution sits past the limit.

## coverage_heatmap

Use it for a gridded field such as signal level over an area, with one contour at the threshold.

```python
ax = page.panel(0, "Signal level and the threshold", grid=None)
recipes.coverage_heatmap(page, ax, x, y, field, threshold=20, vmin=0, vmax=32,
                         cbar_label="Signal level", cbar_ticks=[0, 15, 30])
```

- `field` has shape `(len(y), len(x))`.
- The color ramp runs light to dark in one hue. Don't swap in a rainbow map.
- Set `diverging=True` only when the midpoint means something, such as zero change.
- Set `equal_aspect=True` for planar coordinates. Leave it off for lat/lon grids you want to fill the panel.
- Annotate the contour with `page.note(...)` and put the text over a quiet area of the map.

## zones_map

Use it to show zones as polygons without extra libraries.

```python
zones = {"Zone A": [(0, 0), (6, 0.5), (7, 4)], "Zone B": [...]}
recipes.zones_map(page, ax, zones, highlight="Zone A")
```

- Coordinates are planar (for example meters). The aspect is kept equal and the map is anchored to the top left of the panel.
- Labels get a white halo, so they stay readable over fills.

## zones_map_geo

Use it when the zones come from a GeoDataFrame, or when you want a light basemap under them.

```python
recipes.zones_map_geo(page, ax, gdf, name_col="name", highlight="Zone A", basemap=True)
```

- Needs `pip install geopandas contextily`. The tiles download from the internet.
- If the tiles can't download, the zones still draw and a warning says why.
- Keep the basemap attribution (the CartoDB and OpenStreetMap credit). It is a license condition. Credit the map data in the source line too.
- The CRS defaults to EPSG:3857 so the tiles line up. The function reprojects for you.

## time_series

Use it for lines over time, with direct end labels and shaded event periods.

```python
ax.set_ylim(5, 45)   # set limits first if you need specific ones
recipes.time_series(page, ax, months, series, highlight="Site 1",
                    events=[(np.datetime64("2025-03"), np.datetime64("2025-08"), "Event")])
```

- `x` can be numbers or dates. For dates the function picks a tick locator from the span (years, January and July, or automatic) and uses compact labels.
- End labels move apart to avoid collisions. Keep the right margin wide enough with `margin_right=0.75` on the page.

## range_bars

Use it for the spread of a Monte Carlo or forecast result per scenario. A bar runs from low to high and a dot marks the median.

```python
ax = page.panel(2, "Spread by scenario", grid="x")
recipes.range_bars(page, ax, ["Low", "Base", "High"], low=[4, 8, 14], mid=[9, 17, 31],
                   high=[15, 29, 52], highlight="High")
```

- Change `range_label` if the bar isn't the 5th to 95th percentile. The x label states what the bar means.
- Sorted by the median by default. Pass `sort=False` to keep your order.

## What was checked

- All six recipes render without lint issues on the bundled synthetic examples (`example_onepager.py`, `example_recipes.py`).
- `zones_map_geo` was tested on synthetic polygons with and without a basemap, and no basemap warning appeared. The basemap image itself was not inspected, so look at it the first time you use it.
- No real project data or NTIA-specific content was used. Check units, thresholds, and source lines against your own analysis before you share a page.

## Related tools

- For NTIA work products, use `theme="ntia"` and follow the `slide-design` skill. It wins on conflicts.
- For MATLAB figures, use `matlab-builtin-first` and the `briefing_style.m` helper that `slide-design` describes.
