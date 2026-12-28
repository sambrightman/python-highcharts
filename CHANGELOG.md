# Changelog

While the version starts with 0, the second number goes up for changes that could affect
existing charts or code, such as a new major version of Highcharts. The third goes up for
fixes and newly supported options. Minor Highcharts releases need no release of this
package.

## 0.6.1 (2026-12-28)

### Fixed

- Charts in notebooks stayed at "Loading...." if they were 3D and had a color such as
  `#ff0000`, or if their JavaScript had `//` comments or left out semicolons.
- A chart `width` in percent, such as `100%`, raised an error in notebooks and drew nothing
  in saved pages. It now fills that part of the notebook's cell or the page.
- Datetimes in `zones` raised an error in Highchart and Highstock.
- Programs built with PyInstaller include the page templates.
- The example notebooks work again, and their saved charts are up to date.
- The heatmap example drew a line.
- The map examples load their maps from jsDelivr. Highcharts' own server refuses many requests
  from browsers, so maps stayed at "Loading....", and clicking a state often did nothing.
- The map drilldown example turned the first map upside down after going back to it.
- The legends of some examples could not be read in dark mode.

## 0.6.0 (2026-12-28)

### Changed

- Series options that used to be left out of the page now reach Highcharts, so charts
  that already set them can look different.
- CSS with variables, such as `var(--highcharts-color-0)`, is written as text. It was taken
  for JavaScript, which broke the page.
- A series without a name is named by Highcharts, which can use its data table or indicator.
  Others are still called "Series 1" and so on.
- Only colors and styles that use the `Highcharts` object, such as
  `Highcharts.getOptions().colors[0]`, are taken for JavaScript, not all that contain the word.
- A series type that is not supported raises an `OptionTypeError` with its name, instead
  of a `KeyError`.

### Added

- Highchart: the series types `arcdiagram`, `bellcurve`, `bullet`, `columnpyramid`,
  `contour`, `cylinder`, `dependencywheel`, `dumbbell`, `flags`, `funnel`, `funnel3d`,
  `histogram`, `item`, `lollipop`, `networkgraph`, `organization`, `packedbubble`,
  `pareto`, `pictorial`, `polygon`, `pyramid`, `pyramid3d`, `sankey`, `scatter3d`,
  `solidgauge`, `streamgraph`, `sunburst`, `tilemap`, `timeline`, `treegraph`,
  `variablepie`, `variwide`, `vector`, `venn`, `waterfall`, `windbarb` and `xrange`.
- Highstock: all of Highcharts' indicators, such as `ema`, `macd`, `rsi` and `bb`, and
  the series types `bubble`, `columnpyramid`, `dumbbell`, `heikinashi`, `hlc`,
  `hollowcandlestick`, `lollipop`, `pointandfigure`, `renko`, `streamgraph`, `timeline`,
  `vector`, `windbarb` and `xrange`.
- Highmap: the series types `contour`, `flowmap`, `geoheatmap`, `pie`, `tiledwebmap`,
  `tilemap` and `variablepie`.
- The `contour` type needs a browser with WebGPU.
- The scripts that a series type needs are loaded automatically.
- `add_series_type`, for series types that your own JavaScript defines.
- The options in Highcharts 13's own definitions, for series, axes, tooltips, legends,
  data labels, markers and most other groups.
- The scripts that these options need are loaded automatically: parallel coordinates, marker
  clusters, drilldown events, pattern fills, series labels, data sorting, last prices, resizable
  axes, and zooming by mouse wheel or in charts without axes, such as sankey.
- `None` for a group of options, such as `title` to hide it.
- Lists of `dataLabels` and `zones`, and numbers as series names.
- The option group `defs`, and `stockTools` in Highstock, with its scripts and styles.
- `bindings` and `events` in the `navigation` options, for custom buttons that add
  annotations and indicators.

### Fixed

- `drillUpButton` in Highchart, `point` events in Highstock and Highmap, and
  `contextButton` in the exporting buttons raised errors.
- `False` or an empty string as a title is written to the page, which hides the title. Other
  values that cannot be used there give a warning instead of being ignored silently.
- Values such as `0` for a `halo` are passed to Highcharts instead of raising an error.
- An empty series name stays empty, instead of becoming "Series 1".

## 0.5.1 (2026-12-28)

### Changed

- Series options that are not supported give a warning. They are still left out of the
  page, as before. `suppress_errors=True` hides the warning.

### Added

- All charts: the option groups `accessibility`, `annotations`, `caption`, `data`,
  `dataTable`, `palette`, `responsive`, `sonification` and `time`. They are passed to
  Highcharts without checking them.
- Highmap: `mapView`, and `series` in `plotOptions`.
- Highstock: `colorAxis`, and `width` and `height` for flags.
- All charts: `zooming`, `scrollablePlotArea`, `styledMode`, `plotBorderRadius` and the
  `render` event for the chart, `format`, `fixed` and `outside` for the tooltip,
  `visible` and `accessibility` for axes, and the `inactive` state.
- Highchart: `innerSize` for the pane, and lists of panes.
- Highchart and Highmap: lists of color axes.

### Fixed

- `None` is written to the page as `null`, which turns things off, such as an axis title.
  It was ignored or raised an error.
- Pattern fills, map data given as a list or dict, and `buttonTheme` in Highstock's range
  selector raised errors.
- Setting `plotOptions` a second time raised a `KeyError` if an option was not supported.

## 0.5.0 (2026-12-28)

The first release of this fork. Changes since python-highcharts 0.4.2:

### Changed

- Charts load Highcharts 13 instead of 6. Use `cdn_url` to choose another version.
- Charts follow the dark mode of the reader's system, as Highcharts 13 does. The README tells how
  to keep them light.
- Scripts come from jsDelivr instead of code.highcharts.com.
- Series are part of the chart's options, instead of being added after it is created.
  Automatic axis scales can differ slightly.
- Charts load the accessibility module.
- Highmap loads `highmaps.js` without `highcharts.js`, which it includes.

### Added

- `cdn_url` for all charts, and `offline` for Highstock and Highmap.
- Highstock: the `sma` and `stochastic` indicators, `dropdown` and `floating` in the
  range selector, and `dataGrouping` for its buttons.
- Highmap: `map` in the chart options, and `dateTimeLabelFormats` in the tooltip.
- All charts: `crosshair` with styling options on both axes, `autoRotation` for labels,
  and lists or objects in `dateTimeLabelFormats`.
- The wordcloud series type, the boost module and its options, panning options, and
  datetimes in plot lines and bands.

### Fixed

- Importing the package on Python 3.10 and later, and loading data and maps on 3.9 and
  later.
- JSONP: mixing inline and JSONP series, different data names, several sources in
  Highmap, and the navigator in Highstock.
- `offline=True`, which failed because it loaded a stylesheet that no longer exists.
- Several axes in Highmap, options set in several steps, and times loaded as `Date.UTC`,
  all of which raised an error.
- Pages are saved as UTF-8 on every system.
- `suppress_errors` is no longer written to the page.
