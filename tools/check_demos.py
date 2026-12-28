#!/usr/bin/env python3
"""Report the options in Highcharts' own demos that this package does not support.

The demos come from https://github.com/highcharts/highcharts, at the version in
tests/package.json. They have no clear licence, so they are only downloaded to a cache
folder. Do not commit them, or anything captured from them.

Each demo runs in a browser, to record the options that it gives to Highcharts. Then each
option is set by itself on the Python chart, which can go wrong in three ways:

  refused  the package does not know the option, or the type of its value
  crashed  another error, which is a bug
  lost     there was no error, but the value is not in the page

This needs git, node, a browser and tests/requirements.txt. Set BROWSER_CHANNEL=chrome to
use an installed Chrome. Later runs reuse the captured options, unless --capture is given.

The exit status is 1 if there are any problems, or if too few demos worked to tell.
"""
import argparse
import asyncio
import collections
import contextlib
import importlib
import io
import json
import mimetypes
import os
import re
import subprocess
import sys
import tarfile
import tempfile
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from highcharts import Highchart, Highmap, Highstock  # noqa: E402
from highcharts.highcharts import highchart_types  # noqa: E402
from highcharts.highmaps import highmap_types  # noqa: E402
from highcharts.highstock import highstock_types  # noqa: E402

VERSION = json.loads((ROOT / 'tests/package.json').read_text())['dependencies']['highcharts']
FOLDERS = ['highcharts', 'stock', 'maps']  # there is no Python class for Gantt charts
CLASSES = {'chart': Highchart, 'stockChart': Highstock, 'mapChart': Highmap}
TYPES = {Highchart: highchart_types, Highstock: highstock_types, Highmap: highmap_types}
# These hold data, not options with names that the package could know
WHOLE_OPTIONS = [('chart', 'map'), ('data',), ('dataTable',), ('mapView',)]
# Series types that a demo defines, and what they are based on
OWN_TYPES = {'flame': 'columnrange', 'lowmedhigh': 'boxplot'}
# Options that a demo made up for its own code
OWN_OPTIONS = {
    'highcharts/accessible-line': ['website'],
    'highcharts/bar-force': ['headSize'],
    'highcharts/column-comparison': ['countries'],
    'highcharts/donut-chart': ['chart.custom'],
    'highcharts/line-custom-entrance-animation': ['plotLines.animation'],
    'highcharts/neural-network': ['xAxis.custom'],
    'stock/candlestick-volume-width': ['baseVolume'],
    'stock/rangeselector-datagrouping': ['_navigator'],
}
# Options without any effect. None is in the documentation or read by the code of any major
# version since 4, except for fillOpacity, which these types do not use.
NO_EFFECT = [
    'navigationBindings', 'plotOptions.scatter.depth', 'plotOptions.scatter.height',
    'plotOptions.scatter.width',
    'plotOptions.series.type', 'rangeSelector.animate', 'series(dependencywheel).fillOpacity',
    'series(line).fillOpacity', 'tooltip.zIndex', 'xAxis.gapGridLineWidth',
    'xAxis.labels.animate', 'yAxis.name',
]
MAX_ITEMS = 5  # of each array. The rest of the data tells us nothing new.

# Runs between Highcharts' scripts and the demo's
HOOK = r"""
window.captured = [];
(() => {
  const copy = (value, parents) => {
    if (typeof value === 'function') return {$js: value.toString()};
    if (typeof value === 'number') return isFinite(value) ? value : null;
    if (value instanceof Date) return value.getTime();
    if (value === null || typeof value !== 'object') return value;
    if (ArrayBuffer.isView(value)) value = Array.from(value);
    if (parents.includes(value) || value instanceof Node) return null;
    parents = parents.concat([value]);
    if (Array.isArray(value)) return value.slice(0, MAX_ITEMS).map(v => copy(v, parents) ?? null);
    return Object.fromEntries(Object.entries(value).filter(e => e[1] !== undefined)
      .map(([k, v]) => [k, copy(v, parents)]));
  };
  const record = (kind, args) => {
    const options = [...args].find(a => a && typeof a === 'object' && !(a instanceof Node));
    if (options) captured.push({kind, options: copy(options, [])});
  };
  const kinds = {chart: 'chart', stockChart: 'stockChart', mapChart: 'mapChart',
                 Chart: 'chart', StockChart: 'stockChart', MapChart: 'mapChart'};
  for (const [name, kind] of Object.entries(kinds)) {
    if (window.Highcharts && Highcharts[name]) Highcharts[name] = new Proxy(Highcharts[name], {
      apply: (f, self, args) => { record(kind, args); return Reflect.apply(f, self, args); },
      construct: (f, args) => { record(kind, args); return Reflect.construct(f, args); },
    });
  }
})();
""".replace('MAX_ITEMS', str(MAX_ITEMS))


# Made-up data

def forecast():
    return json.dumps({'properties': {'timeseries': [{
        'time': '2025-06-%02dT%02d:00:00Z' % (1 + hour // 24, hour % 24),
        'data': {
            'instant': {'details': {
                'air_temperature': 10 + hour % 7, 'wind_speed': 1 + hour % 9,
                'wind_from_direction': hour * 15 % 360, 'air_pressure_at_sea_level': 1010 + hour % 5}},
            'next_1_hours': {'summary': {'symbol_code': 'cloudy'},
                             'details': {'precipitation_amount': hour % 3}},
        }} for hour in range(60)]}})


def sheet():
    """Columns that suit both maps: codes, names, two counts and a percentage."""
    codes = ['CA', 'TX', 'NY', 'FL', 'US', 'FR', 'BR', 'IN']
    return json.dumps({'values': [
        ['code'] + codes, ['name'] + ['Place ' + code for code in codes],
        *([str(name)] + [str(name * 10 + i * 7) for i in range(len(codes))] for name in range(2, 9))]})


CONNECTOR = """window.HighchartsConnectors = {Morningstar: {TimeSeriesConnector: class {
  constructor(options) { this.options = options; }
  async load() { return this; }
  getTable() {
    const rows = [...Array(600).keys()], columns = {Date: rows.map(i => 1609718400000 + i * 864e5)};
    const add = (name, extra) => { columns[name] = rows.map(i => 100 + i % 17 + extra); };
    for (const id of ['0P0000OQN8', '0P0000006A', ...this.options.securities.map(s => s.id)]) {
      add(id, 0);
      Object.entries({Open: 1, High: 5, Low: -5, Close: 2, Volume: 900}).forEach(
        ([name, extra]) => add(id + '_' + name, extra));
    }
    return {columns};
  }
}}};"""

# Without these, the toolbar of the stock tools makes the chart grow all the time
NEEDED_STYLES = r'/css/(stocktools/gui|annotations/popup)\.css$'

# These services refuse this script. The demos only need something of the same form.
MADE_UP = [
    (r'^https://api\.met\.no/', forecast),
    (r'^https://sheets\.googleapis\.com/', sheet),
    (r'/connectors-morningstar\.js$', lambda: CONNECTOR),
]


# Fetching

def run(*command, **kwargs):
    return subprocess.run(command, check=True, stdout=subprocess.PIPE, text=True, **kwargs).stdout


def fetch(cache):
    """Download the demos, their data and the Highcharts package. Return their folders."""
    repo, package = cache / 'repo', cache / 'package'
    if not (repo / 'samples').exists():
        run('git', '-c', 'advice.detachedHead=false', 'clone', '--quiet', '--depth=1',
            '--filter=blob:none', '--sparse', '--branch=v' + VERSION,
            'https://github.com/highcharts/highcharts.git', str(repo))
        run('git', 'sparse-checkout', 'set', '--no-cone', '/samples/data/',
            *('/samples/%s/demo/' % name for name in FOLDERS), cwd=str(repo))
    if not package.exists():
        url = 'https://registry.npmjs.org/highcharts/-/highcharts-%s.tgz' % VERSION
        with urllib.request.urlopen(url) as response:
            content = io.BytesIO(response.read())
        with tarfile.open(fileobj=content) as archive:
            archive.extractall(cache, filter='data')  # everything is in package/
    return repo, package


def demo_script(folder):
    """The demo's JavaScript, compiled if it is TypeScript."""
    if (folder / 'demo.js').exists():
        return (folder / 'demo.js').read_text(encoding='utf-8')
    return run('node', '--no-warnings', '-e', '''
        const source = require('fs').readFileSync(process.argv[1], 'utf8');
        console.log(require('module').stripTypeScriptTypes(source, {mode: 'transform'}));
    ''', str(folder / 'demo.ts'))


# Capturing

class Files:
    """Answers the demos' requests, from the downloaded files where possible."""

    def __init__(self, cache, repo, package):
        self.web, self.repo, self.package = cache / 'web', repo, package
        self.web.mkdir(exist_ok=True)
        self.limit = asyncio.Semaphore(4)

    def local(self, url):
        path = url.split('?')[0]
        data = re.search(r'/samples/data/(.+)', path)
        if data:
            return self.repo / 'samples/data' / data.group(1)
        script = re.match(r'https://code\.highcharts\.com/(?:(?:stock|maps)/)?(?!mapdata/)(.+)', path)
        return self.package / script.group(1) if script else None

    def download(self, url):
        # code.highcharts.com soon refuses clients that load many maps
        url = url.replace('https://code.highcharts.com/mapdata/',
                          'https://cdn.jsdelivr.net/npm/@highcharts/map-collection/')
        path = self.web / re.sub(r'[^\w.]+', '_', url)[-200:]
        if not path.exists():
            request = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
            with urllib.request.urlopen(request, timeout=20) as response:
                path.write_bytes(response.read())
        return path

    async def answer(self, route):
        request = route.request
        if request.resource_type in ('stylesheet', 'image', 'font', 'media') and not (
                re.search(NEEDED_STYLES, request.url)):
            return await route.fulfill(body='')
        for pattern, make in MADE_UP:
            if re.search(pattern, request.url):
                return await route.fulfill(
                    body=make(), headers={'Access-Control-Allow-Origin': '*'})
        path = self.local(request.url)
        if not path or not path.is_file():
            try:
                async with self.limit:
                    path = await asyncio.to_thread(self.download, request.url)
            except (OSError, ValueError) as error:
                return await route.fulfill(status=getattr(error, 'code', 502))
        await route.fulfill(
            body=path.read_bytes(), headers={'Access-Control-Allow-Origin': '*'},
            content_type=mimetypes.guess_type(request.url.split('?')[0])[0] or 'text/plain')


async def capture_demo(browser, files, folder):
    """Return the options of the demo's charts, and any errors on the page."""
    html = (folder / 'demo.html').read_text(encoding='utf-8')
    page = await browser.new_page()
    errors = []
    page.on('pageerror', lambda error: errors.append(str(error).splitlines()[0]))
    body = '<!DOCTYPE html><meta charset="utf-8"><body>%s<script>%s</script><script%s>%s</script>' % (
        html, HOOK, ' type="module"' if re.search(r'^import ', demo_script(folder), re.M) else '',
        demo_script(folder).replace('</script', '<\\/script'))
    try:
        await page.route('**/*', files.answer)
        await page.route('http://localhost/', lambda route: route.fulfill(
            content_type='text/html', body=body))
        await page.goto('http://localhost/')
        with contextlib.suppress(Exception):  # report it as a demo without charts
            await page.wait_for_function('window.captured && captured.length', timeout=15000)
        await page.wait_for_timeout(300)  # for demos with several charts
        return {'charts': await page.evaluate('window.captured || []'), 'errors': errors}
    finally:
        await page.close()


async def capture(cache, pattern):
    from playwright.async_api import async_playwright
    repo, package = fetch(cache)
    files = Files(cache, repo, package)
    folders = [path.parent for name in FOLDERS
               for path in sorted((repo / 'samples' / name / 'demo').glob('*/demo.html'))
               if re.search(pattern, '%s/%s' % (name, path.parent.name))]
    results, pages = {}, asyncio.Semaphore(6)

    async def one(folder):
        name = '%s/%s' % (folder.parent.parent.name, folder.name)
        async with pages:
            try:
                results[name] = await capture_demo(browser, files, folder)
            except Exception as error:  # noqa: B902 (one demo must not stop the rest)
                results[name] = {'charts': [], 'errors': [str(error).splitlines()[0]]}

    async with async_playwright() as playwright:
        browser = await playwright.chromium.launch(channel=os.environ.get('BROWSER_CHANNEL'))
        await asyncio.gather(*map(one, folders))
        await browser.close()
    return dict(sorted(results.items()))


# Checking

def is_js(value):
    return isinstance(value, dict) and set(value) == {'$js'}


def to_python(value):
    """What a user would write in Python: JavaScript functions are strings."""
    if is_js(value):
        return value['$js']
    if isinstance(value, dict):
        return {k: to_python(v) for k, v in value.items()}
    if isinstance(value, list):
        return [to_python(v) for v in value]
    return value


def is_whole(path, value):
    """Whether a value only makes sense as a whole: a function, a color or a map."""
    return is_js(value) or path[-1:] == ('mapData',) or path in WHOLE_OPTIONS or (
        isinstance(value, dict) and bool({'linearGradient', 'radialGradient', 'pattern'} & set(value)))


def leaves(value, path=()):
    """Yield the path and value of each option. Items of a list of objects have key 0."""
    if is_whole(path, value):
        yield path, value
    elif isinstance(value, dict) and value:
        for key, item in value.items():
            yield from leaves(item, path + (key,))
    elif isinstance(value, list) and value and all(
            isinstance(v, dict) and not is_js(v) for v in value):
        for item in value:
            yield from leaves(item, path + (0,))
    else:
        yield path, value


def nest(path, value):
    for key in reversed(path):
        value = [value] if key == 0 else {key: value}
    return value


def find(value, path):
    for key in path:
        if isinstance(value, list) and len(value) == 1 and not isinstance(key, int):
            value = value[0]  # the package writes some single objects as a list
        value = value[key]
    return value


def encode(chart, value):
    """Encode a value as the chart does when it builds the page."""
    encoder = importlib.import_module(type(chart).__module__).HighchartsEncoder
    return json.dumps(value, cls=encoder)


def survives(chart, holder, path, value):
    """Whether the page has the value, given the object that holds the options."""
    text = encode(chart, holder)
    if is_js(value):
        # Only compare the letters, as the encoder changes white space
        source = re.sub(r'\\[nrt]|\W', '', value['$js'], flags=re.ASCII)
        return source[:200] in re.sub(r'\\u[0-9a-f]{4}|\\[nrt]|\W', '', text, flags=re.ASCII)
    try:
        return find(json.loads(text), path) == value
    except ValueError:  # the page has JavaScript there, such as a color function
        return str(value) in text
    except (KeyError, IndexError, TypeError):
        return False


def accepts_group(cls, name):
    """Some groups are only added to the chart when they are set."""
    try:
        cls().set_options(name, {})
    except KeyError:
        return False
    return True


def chart_with_own_types(cls, *kinds):
    chart = cls()
    for kind in kinds:
        if kind in OWN_TYPES:
            chart.add_series_type(kind, OWN_TYPES[kind])
    return chart


def set_option(cls, path, value):
    """Set one option. Return whether it is in the page."""
    chart = chart_with_own_types(cls, *path)
    chart.set_options(path[0], to_python(nest(path[1:], value)))
    holder = chart.setOptions if path[0] in chart.setOptions else chart.options
    return survives(chart, holder, path, value)


def set_series_option(cls, kind, path, value):
    chart = chart_with_own_types(cls, kind)
    options = {} if path[0] == 'data' else to_python(nest(path, value))
    data = to_python(value) if path[0] == 'data' else [1]
    chart.add_data_set(data, kind, **options)
    return survives(chart, chart.data_temp[0], path, value)


def attempt(function, *args):
    """Return None if the option works, or the problem and its explanation."""
    try:
        with contextlib.redirect_stdout(io.StringIO()):  # the package prints on errors
            return None if function(*args) else ('lost', '')
    except Exception as error:  # noqa: B902 (any error is a result)
        refused = type(error).__name__ == 'OptionTypeError'
        return ('refused' if refused else 'crashed',
                str(error) if refused else '%s: %s' % (type(error).__name__, error))


def shorten(path, message):
    """End the path at the option that the error is about, if it says so."""
    named = re.search(r'(?:Not An Accepted Option Type|Option): (\w+)', message)
    if named and named.group(1) in path:
        return path[:path.index(named.group(1)) + 1]
    return path


def show(path):
    return '.'.join('[]' if key == 0 else str(key) for key in path).replace('.[]', '[]')


class Report:
    def __init__(self):
        self.demos = collections.defaultdict(set)
        self.reasons = {}
        self.known = {}
        self.works = set()
        self.ignored = set()

    def ignore(self, demo, cls, option):
        """Whether to ignore an option because it is not one of Highcharts'."""
        text = '.%s.' % option.replace('[]', '')
        if any('.%s.' % name in text for name in NO_EFFECT + OWN_OPTIONS.get(demo, [])):
            self.ignored.add((cls, option))
            return True
        return False

    def check(self, demo, cls, prefix, path, value, function, *args):
        if self.ignore(demo, cls, prefix + show(path)):
            return
        # The result depends on the kind of value, but hardly on the value itself
        key = (cls, prefix, path, 'js' if is_js(value) else type(value).__name__)
        if key not in self.known:
            self.known[key] = attempt(function, *args)
        problem = self.known[key]
        if not problem:
            self.works.add(key[:3])
            return
        short = shorten(path, problem[1])
        name = prefix + show(short)
        # The type says nothing about an option that contains others
        kind = '' if short != path else 'function' if is_js(value) else type(value).__name__
        row = (cls.__name__, problem[0], name)
        self.demos[row].add(demo)
        self.reasons.setdefault(row, (problem[1], kind))

    def chart(self, demo, cls, options):
        known = cls().options
        for key, value in options.items():
            if key == 'series' or self.ignore(demo, cls, key):
                continue
            if key not in known and not accepts_group(cls, key):
                row = (cls.__name__, 'refused', key)
                self.demos[row].add(demo)
                self.reasons.setdefault(row, ('no such group of options', ''))
                continue
            for path, leaf in leaves(value, (key,)):
                if path[:2] == ('drilldown', 'series'):
                    continue
                if len(path) == 1 and not leaf:
                    continue  # an empty group
                self.check(demo, cls, '', path, leaf, set_option, cls, path, leaf)
        groups = [options.get('series')]
        if isinstance(options.get('drilldown'), dict):
            groups.append(options['drilldown'].get('series'))
        default = (options.get('chart') or {}).get('type') or (
            'map' if cls is Highmap else 'line')
        for group in groups:
            for series in group if isinstance(group, list) else [group]:
                if isinstance(series, dict):
                    self.series(demo, cls, series.get('type') or default, series)

    def series(self, demo, cls, kind, series):
        if OWN_TYPES.get(kind, kind) not in TYPES[cls].PLOT_OPTION_ALLOWED_ARGS:
            row = (cls.__name__, 'refused', 'series type %s' % kind)
            self.demos[row].add(demo)
            self.reasons.setdefault(row, ('no such series type', ''))
            return
        for key, value in series.items():
            if key == 'type':
                continue
            pairs = [((key,), value)] if key == 'data' else leaves(value, (key,))
            for path, leaf in pairs:
                self.check(demo, cls, 'series(%s).' % kind, path, leaf,
                           set_series_option, cls, kind, path, leaf)

    def print(self, limit):
        for name in ('Highchart', 'Highstock', 'Highmap'):
            for problem in ('crashed', 'lost', 'refused'):
                rows = sorted((-len(demos), row[2]) for row, demos in self.demos.items()
                              if row[:2] == (name, problem))
                if not rows:
                    continue
                print('\n%s: %d %s' % (name, len(rows), problem))
                for count, option in rows[:limit]:
                    row = (name, problem, option)
                    reason, kind = self.reasons[row]
                    print('  %3d  %-48s %-9s %-30s %s' % (
                        -count, option, kind, min(self.demos[row]), reason[:90]))
                if len(rows) > limit:
                    print('       and %d more' % (len(rows) - limit))


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('pattern', nargs='?', default='',
                        help='only check demos matching this, such as "stock/" or "pie"')
    parser.add_argument('--capture', action='store_true', help='run the demos again')
    parser.add_argument('--limit', type=int, default=25, help='rows for each problem')
    parser.add_argument('--cache', type=Path, help='where to keep the downloaded files',
                        default=Path(tempfile.gettempdir()) / 'python-highcharts-demos')
    args = parser.parse_args()

    cache = args.cache / VERSION
    cache.mkdir(parents=True, exist_ok=True)
    saved = cache / 'captured.json'
    captured = json.loads(saved.read_text(encoding='utf-8')) if saved.exists() else {}
    if args.capture or not captured:
        captured.update(asyncio.run(capture(cache, args.pattern if captured else '')))
        saved.write_text(json.dumps(captured), encoding='utf-8')

    report = Report()
    demos = {name: demo for name, demo in captured.items() if re.search(args.pattern, name)}
    for name, demo in demos.items():
        for chart in demo['charts']:
            report.chart(name, CLASSES[chart['kind']], chart['options'])

    missing = [(name, demo['errors']) for name, demo in demos.items() if not demo['charts']]
    print('Highcharts %s: %d demos, %d without a chart. %d different options work, and %d are '
          'ignored.' % (VERSION, len(demos), len(missing), len(report.works), len(report.ignored)))
    if missing:
        print('Those without a chart may need a service or product that is not available here:')
    for name, errors in missing:
        print('  %-40s %s' % (name, '; '.join(errors)[:100]))
    report.print(args.limit)
    if len(missing) * 10 > len(demos) or not demos:
        sys.exit('\nToo few demos made a chart, so this may have missed problems.')
    sys.exit(1 if report.demos else 0)


if __name__ == '__main__':
    main()
