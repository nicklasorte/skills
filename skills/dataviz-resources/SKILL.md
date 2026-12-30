---
name: "dataviz-resources"
description: "Build polished one-page data visualizations in Python and find libraries and mapping tools. Use for charts, CDFs, coverage heat maps, zone maps, site and facility maps, and library picks."
---

# One-page data visualizations in Python

This skill gives you a tested toolkit for finished one-page charts, plus an index of Python libraries and galleries for everything else. The toolkit makes pages that follow a gray-plus-one-accent style, label marks directly, and check themselves for overlaps, small text, low contrast, and color-blind problems.

## Choose a path

| The user wants | Do this |
| --- | --- |
| A finished, static one-pager (PNG, PDF, SVG) | Use the toolkit below |
| NTIA or other work-product figures | Use the toolkit with `theme="ntia"` and follow `slide-design` |
| Native, editable PowerPoint charts | Use `slide-design` and the `pptx` skill, not this toolkit. For a native map, also follow the [site maps](#site-maps) build rules. |
| MATLAB figures | Use `matlab-builtin-first` |
| Interactive charts, dashboards, or maps in a browser | Pick a library from [references/index.md](references/index.md) |
| A library recommendation or example code | Open [references/index.md](references/index.md) |
| A map and you're unsure which map type fits | Use the [map type examples](#map-type-examples) below |
| A map of sites or facilities that differ by type, owner, or status | Use the [site maps](#site-maps) section below |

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

## Build figures that live in a repo

When figures go into a paper in a repo, commit the code with them.

- Write one script per figure and one shared helper module (page setup, box and arrow helpers, paths). Add a driver script that rebuilds every figure and removes the review files (`*.review.png`, `*.meta.json`, `*.svg`) that `review.py` and `save()` leave behind.
- Compute every number in a headline from the data in the script, and assert counts against the raw file and against any number the paper already states, so a changed input fails the build.
- Label a schematic as an illustration. Don't type scores or counts onto it as if they came from a run.
- Name the unit in the title (records or radars, not both), and name series as the file defines them.

### Toolkit gotchas found in use

- `OnePager` takes `margin_right` but not `margin_left`. For long y-axis labels, wrap them with `\n`.
- Layout `hero-right2` has three panels (0 is the wide hero). Use `panel(2)` for a text note with `axis("off")` when you need only two charts.
- Text on a filled box fails the contrast lint because the lint reads the page background. Draw boxes with a colored outline and dark text instead of a white-on-accent fill, and put text over bars in a bordered box with the page background color.
- A log-scale bar has no zero. Use a dot-and-line plot and say "log scale" in the subhead.
- Light basemap land fills (about #E6E6E6) trigger a mark-contrast warning by design. Note the warning in the status entry instead of darkening the land.
- For site maps, `pyproj` and `shapely` must be installed (`pip install --break-system-packages pyproj shapely`). Decode the `us-atlas` TopoJSON arcs yourself (delta-encoded, then scale and translate), drop FIPS 02, 15, 60, 66, 69, 72 and 78 from the main map, and put legend labels below the map, not inside it, where Florida or Texas markers collide with them.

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
- Site maps need `pyproj` and `shapely`, plus the `us-atlas` and `world-atlas` TopoJSON packages (`npm pack us-atlas world-atlas`, which works without general internet access). Native PowerPoint maps also need `python-pptx`.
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
| [Pin map](https://datavizproject.com/data-type/pin-map/) | Labeled markers at points of interest. Icon size, color, or type adds values or groups. | 7 | Folium or Kepler.gl for interactive maps, or the [site maps](#site-maps) rules for static pages and slides |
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

The build-it column is a suggestion, not a tested recipe. Only `zones_map`, `zones_map_geo`, and `coverage_heatmap` are tested in this toolkit, on synthetic data. The site-map rules below come from building real site maps for a federal site list, not from the toolkit scripts.

## Site maps

Use this section when the data is a list of sites (points) that differ by type, owner, or status, such as earth stations by service and agency.

### Pick a layout

| Layout | Use when | Rules |
| --- | --- | --- |
| One map, three encodings | The audience needs the whole picture at once. | Shape is one category (such as service), color is another (such as agency), and a ring is status (such as permanent). Don't add a fourth encoding. Give a site with several services one marker per service, side by side. |
| Small multiples by category | The message is how categories differ across the map. | One map per category. Color only that panel's sites, and draw every other site as a small gray dot for context. Use the same extent and scale in every panel. Add a count bar or table beside the maps. |
| Tile grid | State-level counts or status matter more than exact location. | One equal square per state. Shade by count. If every state has exactly one site, shade by status instead, because one flat color says nothing. |
| Focus map with callouts | One group is the story, such as the permanent sites. | Label each site with its name, owner, and one key specification. |
| Numbered reference map plus table | People will look sites up, such as on a backup slide or a coordination call. | Number sites west to east, and give sites within about 40 km one number. Repeat the numbers in a table that carries the attributes. |

For a leadership briefing, lead with the small multiples or the focus map, and put the numbered map in the backup slides.

### Build rules

1. **Read the source file in code.** Don't copy rows by hand. Treat a row that has a name but no coordinates as a continuation of the row above, merge duplicate sites, and normalize agency names. List every merge, skipped row, and corrected spelling in the speaker notes.
2. **Project with Albers and use insets.** Use an equal-area projection for the contiguous U.S. Draw Alaska, Hawaii, and Guam as framed insets in the lower left, each with its own local projection and its true aspect ratio. Leave out an inset that has no site. Tune each inset's extent by rendering it.
3. **Use a light basemap.** Build it from the `us-atlas` states and `world-atlas` countries: light gray land, white state borders, a lighter fill for Canada and Mexico, and lakes as holes. Simplify the polygons to the output resolution so the file stays small.
4. **Encode with shape and color together.** Use a different shape for each service (circle, triangle, diamond) and a fixed color for each agency. Check that the shapes stay distinct at 0.13 in. Direct labels and shapes carry the meaning, so the map still reads in grayscale.
5. **Spread overlapping markers lightly.** Run a short repulsion pass (padding about 0.025 in) that pulls each marker back toward its true position. Say in the notes that markers in tight clusters are spread, and that locations are approximate.
6. **Place labels, then look.** Name places, not codes. Put each label beside its marker with at least 0.2 in of clearance. Draw a leader line only when the label sits more than about 0.4 in away. Group a crowded cluster under one label, such as "10 Navy sites, Southern California and Arizona". Keep labels out from under the legend card. Assert in code that every site has a label, render the slide, and fix collisions.
7. **List only what exists.** The legend shows only the services and agencies that appear in the data, with counts. Drop empty categories instead of showing zero rows, and note in the speaker notes that a category disappeared.
8. **Write headlines from the data.** Compute the counts in code and assert each claim before you write the title. For example, assert that two agencies hold six of nine sites and that they lead the third agency. A changed list then fails the build instead of leaving a stale headline. Keep a title to about 40 characters, or it wraps into the template's marking.
9. **Diff before you rebuild.** When a new version of a list arrives, compare it with the previous version and report what was added, removed, and changed, by agency and service. If a large share of the rows disappeared, say so at the top of your reply and ask whether that is intended.
10. **Keep PowerPoint maps native.** Build the basemap from freeform shapes (`build_freeform` in `python-pptx`) and group it. Use native shapes for markers, labels, and legends, and native tables for lookups. Don't use pictures. Add alt text to the basemap group, and check that no shape sits off the slide.
11. **Show location at public precision.** Show federal sites only at the precision public sources already show, mark the figure DRAFT//PRE-DECISIONAL for NTIA work (see `slide-design`), and say "Locations approximate" in the source line.

### Projection and inset routing

```python
from pyproj import Proj

ALBERS = Proj(proj="aea", lat_1=29.5, lat_2=45.5, lat_0=37.5, lon_0=-96, datum="WGS84")

def local_albers(lat0, lon0):   # inset projection centered on the place
    return Proj(proj="aea", lat_1=lat0 - 3, lat_2=lat0 + 3, lat_0=lat0, lon_0=lon0, datum="WGS84")

# box = [x, y, width, height] as fractions of the map frame, from the lower left
INSETS = {
    "AK": dict(box=[0.00, 0, 0.17, 0.235], proj=Proj(proj="aea", lat_1=55, lat_2=65, lat_0=50, lon_0=-154, datum="WGS84")),
    "HI": dict(box=[0.18, 0, 0.16, 0.17],  proj=local_albers(21.45, -157.97)),
    "GU": dict(box=[0.35, 0, 0.075, 0.17], proj=local_albers(13.45, 144.78)),
}

def region_of(lat, lon):
    if lat > 50 and lon < -129: return "AK"
    if lon < -150 and lat < 30: return "HI"
    if lon > 100: return "GU"
    return "MAIN"
```

Project each site with the projection for its region, then convert the projected x and y to a fraction of the frame: the main map uses the frame's projected extent, and an inset uses its own extent and `box`. This router doesn't handle the Aleutians west of 180° or other territories, so add a region when a site needs one.