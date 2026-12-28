# Changelog

While the version starts with 0, the second number goes up for changes that could affect
existing charts or code, such as a new major version of Highcharts. The third goes up for
fixes and newly supported options. Minor Highcharts releases need no release of this
package.

## 0.5.0 (unreleased)

The first release of this fork. Changes since python-highcharts 0.4.2:

### Changed

- Charts load Highcharts 13 instead of 6. Use `cdn_url` to choose another version.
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
