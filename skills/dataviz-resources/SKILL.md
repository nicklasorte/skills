---
name: "dataviz-resources"
description: "Build beautiful, modern one-page data visualizations in Python, and find libraries, galleries, and mapping tools to go with them. Use for polished one-page charts, restyling, CDFs, coverage heat maps, zone maps, and library picks."
---

# One-page data visualizations in Python

This skill gives you a tested toolkit for finished one-page charts, plus an index of Python libraries and galleries for everything else. The toolkit makes pages that follow a gray-plus-one-accent style, label marks directly, and check themselves for overlaps, small text, low contrast, and color-blind problems.

## Choose a path

| The user wants | Do this |
| --- | --- |
| A finished, static one-pager (PNG, PDF, SVG) | Use the toolkit below |
| NTIA or other work-product figures | Use the toolkit with `theme="ntia"` and follow `slide-design` |
| Native, editable PowerPoint charts | Use `slide-design` and the `pptx` skill, not this toolkit |
| MATLAB figures | Use `matlab-builtin-first` |
| Interactive charts, dashboards, or maps in a browser | Pick a library from [references/index.md](references/index.md) |
| A library recommendation or example code | Open [references/index.md](references/index.md) |
| A map and you're unsure which map type fits | Use the [map type examples](#map-type-examples) below |

If a link in the index is dead, search the web for the library name plus "gallery" before you say a resource is unavailable.

## Design workflow

Work in this order. The order matters because the headline decides what the chart must show.

1. **Write the headline first.** One sentence that states the takeaway, such as "Region C kept growing while the other three flattened". A topic label like "Growth by region" is not a headline.
2. **Pick one hero chart.** It carries the headline. Everything else supports it. If you can't name the hero, the page has two messages and needs two pages.
3. **Choose one accent.** Show the hero mark in the accent color and everything else in gray. Don't use color to decorate.
4. **Annotate.** Label marks directly and add one callout that says what to notice. Drop legends.
5. **Add the source line.** Every page states its source and units. The subhead gives units and scope.
6. **Review and iterate.** Export, run the review script, look at the contact sheet, fix, repeat.

When a figure supports a decision, quote the computed number in the headline. The recipes return the values they compute, so use those instead of typing numbers twice.

## Build a page

Run Python from the `scripts/` folder, or add it to `sys.path`. Set `MPLBACKEND=Agg` on a machine without a display.

```python
from onepager import OnePager
import recipes

page = OnePager(
    headline="Zone A carries most of the risk, and the worst case is far above the median",
    subhead="Share of sites over the limit, by scenario, relative units",
    source="Source: <your analysis, with date>.",
    theme="modern",             # or "ntia"
    layout="hero-bottom3",      # see the list below
    alt="Map of three zones with Zone A highlighted, and three small charts ...",
)
ax = page.panel(0, title="Zone A is the largest zone", grid=None)
recipes.zones_map(page, ax, zones, highlight="Zone A")
share = recipes.cdf_exceedance(page, page.panel(1, "Share over the limit"), samples, threshold=1.5)
page.save("out/risk_page")      # PNG at 300 dpi, PDF, SVG, alt text, metadata
```

Layouts: `hero`, `hero-right2`, `hero-bottom3`, `grid2x2`, `kpi3-hero`, `kpi3-hero-bottom2`. Panels are numbered in reading order, starting at 0.

Helpers on the page: `panel`, `kpi`, `bars`, `lines`, `ref_line`, `note`. The recipes are in [references/recipes.md](references/recipes.md): `cdf_exceedance`, `coverage_heatmap`, `zones_map`, `zones_map_geo`, `time_series`, and `range_bars`.

Two working examples with synthetic data are in `scripts/example_onepager.py` and `scripts/example_recipes.py`. Copy one and replace the data. Their source lines say the data is synthetic, so change that line before you share anything.

### Rules that keep the page clean

- Don't call `savefig` with `bbox_inches="tight"`. `page.save()` keeps the page size fixed.
- Bars start at zero. Don't use dual axes. Panels that compare values share a scale.
- Don't use a rainbow color map. Use the theme's ramp.
- Keep text at 8 pt or larger, and larger on a slide. The lint fails smaller text.
- Keep a number and its unit together in the headline with a non-breaking space (`"1,326 sq km"`), so a line never breaks between them.
- On a heat map, move the color bar with `cbar_box=(x, y, w, h)` (axes fractions) to a quiet corner so the threshold contour doesn't run through its label.
- Supply `alt=` text that states the chart type and the takeaway.

## Render and review loop

The page isn't done until you have looked at it.

1. Export with `page.save("out/name")`. Fix any lint messages it prints.
2. Run `python scripts/review.py out/name.png`.
3. Open `out/name.review.png`. It shows the page in color, grayscale, and two red-green color-blindness simulations.
4. Answer the ten checklist questions the script prints. Fix every "no".
5. Re-export and review again. Stop when the script exits with status 0 and the checklist is all yes.

The review script checks text overlap, off-page or margin text, minimum font size, text and mark contrast, legends, missing alt text, and palette distance under color blindness. It can't judge whether the headline is true or the chart is honest, so you still check the numbers against the analysis output.

## Accessibility and print checks

- **Color:** the highlight must still stand out in grayscale, and no two marks that carry meaning may merge under color-blind simulation. Direct labels cover the rest.
- **Contrast:** text needs 4.5:1 against its background (3:1 for large text), and marks need 3:1. In the NTIA theme the accent blue passes only for bold text, so the toolkit uses it for bold text only.
- **Size:** body text at least 8 pt on the printed page.
- **Alt text:** written into the PNG, PDF, and SVG metadata, and into a `.alt.txt` file next to the export. Paste it where the figure is placed.
- **Print:** the PDF embeds editable fonts (Type 42), so it prints sharp and the text is selectable.

## NTIA and other work products

For NTIA work, use the `slide-design` skill together with this one. If the two disagree, `slide-design` wins.

- Use `theme="ntia"`. It sets the NTIA palette and serif type, and it adds the DRAFT//PRE-DECISIONAL marking. Don't turn the marking off.
- A standalone figure carries a title, a source line, and the marking.
- Follow `slide-design` for ghost decks, chart-type choice, number consistency, and Section 508.
- Use the `dataviz` skill for general chart color and layout rules. `slide-design` wins over it too.

## Install and limits

- Needs Python with matplotlib, numpy, and Pillow. `zones_map_geo` also needs `pip install geopandas contextily`, and the tiles need internet access.
- The `modern` theme uses the Inter font. If it isn't installed, matplotlib falls back to a default font and the wrapping may shift, so re-run the review.
- The NTIA theme uses Liberation Serif or Times. Check the PDF fonts if the page goes into an official product.
- The recipes were tested on synthetic data. Check units, thresholds, and sources against your own analysis.

## More resources

- [references/recipes.md](references/recipes.md): each recipe, with when to use it and what to watch for.
- [references/index.md](references/index.md): Python libraries, Matplotlib style add-ons, galleries, and geospatial tools.
- [Data Viz Project](https://datavizproject.com): A catalog of about 190 visualization types from the agency Ferdio. Each type has a description and a set of example images. Filter by Input (such as Geolocation), Function (such as Geospatial), or Shape (such as Map).

## Map type examples

Use this section to pick a map type before you build, and to find reference images to match. Each link goes to a Data Viz Project page that has a description and a set of example images. The images are unlabeled third-party screenshots, so open the page to browse them. Don't copy or embed them in a work product.

The last column maps each type to the toolkit or library to use.

| Map type | What it shows | Examples on page | Build it with |
| --- | --- | --- | --- |
| [Choropleth map](https://datavizproject.com/data-type/choropleth-map-2/) | Regions shaded by one statistic, such as density or unemployment. | 15, including a Commonwealth heat map, a Global Peace Index map, and an NYT unemployment map | `recipes.zones_map` or `recipes.zones_map_geo` |
| [Bubble map](https://datavizproject.com/data-type/bubble-map-chart/) | Circles at locations, sized by value. | 14 | GeoPandas plus Matplotlib scatter |
| [Dot density map](https://datavizproject.com/data-type/dot-density-map/) | Each dot is one instance or a fixed quantity. Clusters show concentration. | 7 | GeoPandas plus Matplotlib scatter |
| [Pin map](https://datavizproject.com/data-type/pin-map/) | Labeled markers at points of interest. Icon size, color, or type adds values or groups. | 7 | Folium or Kepler.gl |
| [Bar chart on a map](https://datavizproject.com/data-type/map-bar-chart/) | A bar at each location, with height showing the value. | 8 | Matplotlib inset axes, or pydeck for 3D columns |
| [Pie chart on a map](https://datavizproject.com/data-type/pie-chart-map/) | A part-to-whole breakdown at each location. | 4 | Matplotlib inset axes |
| [Cartogram](https://datavizproject.com/data-type/cartogram/) | Region area is distorted so it encodes a value, such as population. | 13 | Plotly or a dedicated cartogram package |
| [Isoline map](https://datavizproject.com/data-type/isoline-map/) | Contours of a continuous value, such as temperature, rainfall, or signal level. Includes a USDA hardiness zone map. | 8 | `recipes.coverage_heatmap` with a threshold contour |
| [Topographic map](https://datavizproject.com/data-type/topographic-map/) | Terrain with elevation contour lines. | 8 | Matplotlib `contour` plus contextily |
| [Profile map](https://datavizproject.com/data-type/profile-map/) | A side view of elevation along a line or route. | 10 | Matplotlib line or area plot |
| [Flow map](https://datavizproject.com/data-type/flow-map/) | Quantity moving between places, with line width showing amount. The page cites Minard's 1812 Russia campaign map as the classic. | 4 listed | Plotly or Cartopy with variable line width |
| [Connection map](https://datavizproject.com/data-type/connection-map/) | Lines between places, such as routes or trade links. | 14 | Cartopy great-circle lines, or pydeck arcs |
| [Route map](https://datavizproject.com/data-type/route-map/) | An ordered path from a start point to an end point. | 18 | GeoPandas lines over contextily tiles |
| [Transit map](https://datavizproject.com/data-type/transit-map/) | Schematic routes and stops of a public transport network. | 18 | Matplotlib with straight and 45-degree segments |

How to apply these:

1. Name what the map must show: a value per region, a value per point, or movement between places.
2. Pick the row that matches, and open its page to find two or three images close to your goal.
3. Build it with the listed tool. Then apply the one-accent rule from the design workflow, so the hero region or point is the only colored mark.
4. For NTIA work, a choropleth, a bubble map, or a zone map with a threshold contour covers most cases. Avoid the cartogram unless the audience already knows the distortion, because it hides the real geography.

The build-it column is a suggestion, not a tested recipe. Only `zones_map`, `zones_map_geo`, and `coverage_heatmap` are tested in this toolkit.