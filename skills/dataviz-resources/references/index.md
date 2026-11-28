# Library, gallery, and mapping index

Use this index to pick a library, find example code to adapt, and apply a clean style. Search the linked galleries for a close example before writing a chart from scratch.

## Choose a library

| Need | Start with |
| --- | --- |
| Interactive chart, HTML export, clean defaults | Plotly |
| Minimal code, grammar-of-graphics style | Altair |
| Statistical plots (distributions, regressions) | Seaborn |
| Full control, print-ready static figures | Matplotlib plus a style add-on |
| ggplot2 syntax in Python | Plotnine or Lets-Plot |
| Interactive app or dashboard | Bokeh, Panel, Streamlit, or Dash |
| Point-and-click exploration of a dataframe | PyGWalker |
| Maps and coverage or zone overlays | See the geospatial section |

## Libraries

- [Plotly](https://plotly.com/python/): Interactive charts. Apply built-in [templates](https://plotly.com/python/templates/) such as `plotly_dark` or `simple_white`.
- [Altair](https://altair-viz.github.io/): Declarative charts with clean output and little code.
- [Seaborn](https://seaborn.pydata.org/): Statistical plots built on Matplotlib, with better defaults.
- [Matplotlib](https://matplotlib.org/): The base layer. Browse the [style sheet reference](https://matplotlib.org/stable/gallery/style_sheets/style_sheets_reference.html) for built-in looks.
- [Plotnine](https://github.com/has2k1/plotnine): ggplot2 grammar for Python. The README links to the full documentation.
- [Lets-Plot](https://lets-plot.org/python): ggplot-style plotting from JetBrains, with interactive output.
- [Bokeh](https://bokeh.org/): Interactive browser plots.
- [Panel](https://panel.holoviz.org/), [Streamlit](https://streamlit.io/), and [Dash](https://dash.plotly.com/): Dashboards and apps.
- [PyGWalker](https://github.com/Kanaries/pygwalker): Tableau-style exploration inside a notebook.

## Matplotlib style add-ons

- [SciencePlots](https://github.com/garrettj403/SciencePlots): Publication-style themes. Run `import scienceplots` before `plt.style.use('science')`. The default style needs a LaTeX install, so add the `no-latex` style when LaTeX isn't available.
- [mplcyberpunk](https://github.com/dhaitz/mplcyberpunk): Dark, neon look.
- [matplotx](https://github.com/nschloe/matplotx): Extra color schemes and plotting helpers.

## Galleries to copy from

- [Python Graph Gallery](https://python-graph-gallery.com/): The best source for polished examples. Each chart includes full code, and many use custom Matplotlib designs.
- [Plotly example gallery](https://plotly.com/python/): Browse by chart type and copy the code.
- [Altair example gallery](https://altair-viz.github.io/gallery/): Short, clean recipes.
- GitHub topics [data-visualization](https://github.com/topics/data-visualization) and [matplotlib](https://github.com/topics/matplotlib): Find custom style repos and one-off designs.

## Geospatial and mapping

- [GeoPandas](https://geopandas.org/): Read, analyze, and plot spatial data.
- [contextily](https://contextily.readthedocs.io/): Add basemap tiles under GeoPandas plots.
- [Cartopy](https://scitools.org.uk/cartopy/): Map projections for static maps.
- [Folium](https://python-visualization.github.io/folium/): Interactive Leaflet maps.
- [pydeck](https://deckgl.readthedocs.io/): deck.gl layers for large datasets and 3D.
- [Kepler.gl](https://kepler.gl/): Modern, interactive map exploration. Strong for coverage and zone overlays.

