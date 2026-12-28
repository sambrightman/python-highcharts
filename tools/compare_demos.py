#!/usr/bin/env python3
"""Draw Highcharts' own demos from Python, and compare them with the originals.

check_demos.py checks that each option reaches the page. This checks whole charts. It makes
each demo's chart in Python and compares the drawing with that of

  A  the demo's options and scripts, without Python. It also has the scripts that every
     Python chart loads.
  C  the demo's options with the scripts that Python loads, if it is not the same as A

If only A differs, the scripts are the reason. Then it also draws the Python chart with the
demo's scripts, as a user can do with add_JSsource. Some scripts change every chart that has
them, such as those for themes and series labels, so the package cannot know who wants them.
Otherwise Python changed the options.
Time stands still and random numbers are the same in each. Most style sheets are left out,
and so is the code around the demo's chart, but not the rest of its page, such as tables.

It compares the text of the SVG. To see the differences, use --pictures. Do not publish the
pictures: see check_demos.py about the demos' licence, and for what this needs.
"""
import argparse
import asyncio
import base64
import collections
import json
import os
import re
import sys
import tempfile
import warnings
from pathlib import Path

import check_demos
from check_demos import CLASSES, HOOK, MAX_ITEMS, VERSION, Files, Report, encode, fetch, is_js, show
from highcharts import Highmap
from highcharts.passthrough import GROUP_STYLES

CDN = 'https://code.highcharts.com'  # answered from the npm package
# Demos that need the code before the chart, for its names or series types
OWN_CODE = ['highcharts/advanced-accessible', 'highcharts/area-race-chart', 'highcharts/flame',
            'highcharts/line-race']
START = 1750000000000
# Charts with simulations, such as packed bubbles, end in one of two drawings at random, even
# without Python. With this many attempts, one in about a thousand of them seems to differ.
ATTEMPTS = 10

SEED = '''(() => {
  let seed = 1;
  Math.random = () => (seed = seed * 16807 % 2147483647) / 2147483647;
})();'''

# The drawings, and the options that Highcharts got
RESULT = r'''() => {
  const copy = (value, parents) => {
    if (typeof value === 'function') return 'function';
    if (value === null || typeof value !== 'object') return value;
    if (parents.includes(value) || value instanceof Node || parents.length > 12) return null;
    parents = parents.concat([value]);
    if (Array.isArray(value)) return value.slice(0, 50).map(v => copy(v, parents) ?? null);
    return Object.fromEntries(Object.entries(value).filter(e => e[1] !== undefined)
      .map(([k, v]) => [k, copy(v, parents)]));
  };
  const charts = (window.Highcharts?.charts || []).filter(Boolean);
  return {drawing: charts.map(c => c.container.innerHTML).join('\n'),
          options: charts.length ? copy(charts[0].userOptions, []) : null};
}'''


def as_function(source):
    """Write arrow functions and methods as the package's users have to."""
    source = source.strip()
    if re.match(r'(async\s+)?function\b', source):
        return source
    method = re.match(r'(async\s+)?(?!async\b)[\w$]+\s*(\([^)]*\)\s*\{)', source)
    if method:
        return '%sfunction %s' % (method.group(1) or '', source[method.start(2):])
    return 'function () { return (%s).apply(this, arguments); }' % source


def clean(demo, cls, value, path=()):
    """Leave out the options that check_demos.py ignores, and rewrite the functions."""
    if is_js(value):
        return {'$js': as_function(value['$js'])}
    if isinstance(value, list):
        return [clean(demo, cls, v, path) for v in value]
    if isinstance(value, dict):
        return {k: clean(demo, cls, v, path + (k,)) for k, v in value.items()
                if not Report().ignore(demo, cls, show(path + (k,)))}
    return value


def javascript(value):
    if is_js(value):
        return '(%s)' % value['$js']
    if isinstance(value, dict):
        return '{%s}' % ','.join('%s:%s' % (json.dumps(k), javascript(v)) for k, v in value.items())
    if isinstance(value, list):
        return '[%s]' % ','.join(map(javascript, value))
    return json.dumps(value).replace('</', '<\\/')


def merge(defaults, options):
    result = dict(defaults)
    for key, value in options.items():
        both = isinstance(value, dict) and isinstance(result.get(key), dict)
        result[key] = merge(result[key], value) if both else value
    return result


def python_chart(cls, options, own_code=''):
    """Make the chart as a user of the package would."""
    options = check_demos.to_python(options)
    chart = cls(cdn_url=CDN)
    types = [name for name in check_demos.OWN_TYPES if "seriesType('%s'" % name in own_code]
    for name in types:
        chart.add_series_type(name, check_demos.OWN_TYPES[name], own_code)
    if own_code and not types:
        chart.add_JSscript(own_code, 'head')
    default = options.get('chart', {}).get('type') or ('map' if cls is Highmap else 'line')
    series = options.pop('series', [])
    drilldown = (options.get('drilldown') or {}).pop('series', [])
    chart.set_dict_options(options)
    for item in series if isinstance(series, list) else [series]:
        item = dict(item)
        chart.add_data_set(item.pop('data', None), item.pop('type', default), **item)
    for item in drilldown:
        item = dict(item)
        chart.add_drilldown_data_set(item.pop('data', None), item.pop('type', default), **item)
    return chart


def script_file(url):
    """The file in the npm package, as some have several URLs."""
    return re.sub(r'^https://code\.highcharts\.com/((stock|maps)/)?(?!mapdata)', '', url)


def rest_of_page(html):
    """What the demo has next to the chart, which can hold its data."""
    html = re.sub(r'<script\b.*?</script>|<link\b[^>]*>', '', html, flags=re.S)
    return html.replace('id="container"', '')


def python_page(chart, html):
    page = chart.htmlcontent
    return page.replace(chart.container, chart.container + rest_of_page(html))


def pages(cls, kind, options, html, own_code=''):
    """Return the pages A, B and C, and B with the demo's scripts."""
    defaults = json.loads(encode(cls(), cls().options))
    del defaults['series']
    chart = python_chart(cls, options, own_code)
    chart.options['chart'].update_dict(renderTo='container')
    page = python_page(chart, html)
    scripts = re.findall(r'<script[^>]*\bsrc="([^"]+)"', html)
    if kind == 'chart' and any(script_file(url) == 'highstock.js' for url in scripts):
        scripts.append(CDN + '/modules/stock.js')
    basic = cls(cdn_url=CDN).JSsource
    known = set(map(script_file, basic))
    scripts = basic + [url for url in scripts if script_file(url) not in known
                       and script_file(url) not in ('highcharts.js', 'highstock.js', 'highmaps.js')]

    # Some demos import these in a style sheet of their own
    toolbar = any(script_file(url) == 'modules/stock-tools.js' for url in scripts)
    styles = [CDN + path for path in GROUP_STYLES['stockTools']] if toolbar else []

    def original(urls, styles=()):
        code = '%s\nHighcharts.%s(%s);' % (own_code, kind, javascript(merge(defaults, options)))
        return '<!DOCTYPE html><html lang="en"><meta charset="utf-8">%s%s%s' % (
            ''.join(['<link href="%s" rel="stylesheet">' % url for url in styles]
                    + ['<script src="%s"></script>' % url for url in urls]),
            '<body style="margin:0;padding:0">' + chart.container + rest_of_page(html),
            '<script>%s</script>' % code)
    a, c = original(scripts, styles), original(chart.JSsource, chart.CSSsource)
    known = set(map(script_file, chart.JSsource))
    chart.add_JSsource([url for url in scripts if script_file(url) not in known])
    chart.add_CSSsource([url for url in styles if url not in chart.CSSsource])
    return a, page, c, python_page(chart, html)


def normal(drawing):
    """Number the random ids by their order."""
    ids = {}
    return re.sub(r'highcharts-[a-z0-9]{5,9}-\d+', lambda match: ids.setdefault(
        match.group(), 'id-%d' % len(ids)), drawing)


async def draw(browser, files, html, picture=False):
    page = await browser.new_page()
    errors, pending = [], set()
    page.on('request', pending.add)
    page.on('requestfinished', pending.discard)
    page.on('requestfailed', pending.discard)
    page.on('pageerror', lambda error: errors.append(str(error).splitlines()[0]))
    page.on('console', lambda message: message.type in ('error', 'warning')
            and 'Highcharts' in message.text and errors.append(message.text.splitlines()[0]))
    try:
        await page.route('**/*', files.answer)
        await page.route('http://localhost/', lambda route: route.fulfill(
            content_type='text/html', body=html))
        await page.add_init_script(SEED)
        await page.clock.install(time=START / 1000)
        await page.clock.pause_at(START / 1000 + 60)
        await page.goto('http://localhost/')
        for time in (100, 5000):
            quiet = 0
            while quiet < 5:  # much faster than waiting for "networkidle"
                await asyncio.sleep(0.02)
                quiet = 0 if pending else quiet + 1
            try:
                await page.clock.run_for(time)
            except Exception as error:  # noqa: B902 (from the demo's own functions)
                errors.append(str(error).splitlines()[0])
        result = await page.evaluate(RESULT)
        if picture:
            result['picture'] = await page.screenshot(full_page=True)
        return dict(result, drawing=normal(result['drawing']), errors=sorted(set(errors)))
    finally:
        await page.close()


async def save_pictures(browser, files, original, python, path):
    """Save a picture with the original on the left and the Python chart on the right."""
    results = await asyncio.gather(*(
        draw(browser, files, html, picture=True) for html in (original, python)))
    page = await browser.new_page(viewport={'width': 2 * 1280 + 20, 'height': 100})
    try:
        await page.set_content('<body style="margin:0;display:flex;gap:20px;background:gray">%s' % (
            ''.join('<img style="align-self:start" src="data:image/png;base64,%s">'
                    % base64.b64encode(result['picture']).decode() for result in results)))
        await page.screenshot(path=str(path), full_page=True)
    finally:
        await page.close()


def differences(a, b, path=()):
    """Yield the options that are not the same."""
    if isinstance(a, dict) and isinstance(b, dict):
        for key in sorted(set(a) | set(b)):
            yield from differences(a.get(key), b.get(key), path + (key,))
    elif isinstance(a, list) and isinstance(b, list) and len(a) == len(b):
        for index, pair in enumerate(zip(a, b)):
            yield from differences(*pair, path + (index,))
    elif a != b and path[-1:] not in (('_id',), ('_range',)) and not (a in (None, {}) and b in (None, {})):
        yield '%s: %.60s -> %.60s' % ('.'.join(map(str, path)), json.dumps(a), json.dumps(b))


def first_difference(a, b):
    a, b = (re.sub('(<)', r'\n\1', text).split('\n') for text in (a, b))
    for one, other in zip(a, b):
        if one != other:
            start = max(len(os.path.commonprefix([one, other])) - 30, 0)
            return '%.40s ... %.90s -> %.90s' % (one, one[start:], other[start:])
    return '%d -> %d elements' % (len(a), len(b))


async def compare(browser, files, demo, chart, html, own_code):
    """Return the result, its explanation, and the pages of the original and Python."""
    cls = CLASSES[chart['kind']]
    options = clean(demo, cls, chart['options'])
    options.get('chart', {}).pop('renderTo', None)
    try:
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter('always')
            a, b, c, with_scripts = pages(cls, chart['kind'], options, html, own_code)
    except Exception as error:  # noqa: B902 (any error is a result)
        return 'python error', ['%s: %s' % (type(error).__name__, error)], None
    notes = ['warning: %s' % w.message for w in caught]
    html = a, b
    a, b = await asyncio.gather(draw(browser, files, a), draw(browser, files, b))
    if a['drawing'] and a['drawing'] == b['drawing'] and a['errors'] == b['errors']:
        return 'same', notes + ['error in both: %s' % e for e in a['errors']], html
    c = await draw(browser, files, c)
    if not a['drawing'] and not c['drawing']:
        return 'original not drawn', a['errors'], html
    same = b['drawing'] == c['drawing'] and b['errors'] == c['errors']
    other = a if same else c
    if same:
        d = await draw(browser, files, with_scripts)
        if d['drawing'] == a['drawing'] and d['errors'] == a['errors']:
            return "same with the demo's scripts", notes, html
    notes += ['error: %s' % e for e in b['errors'] if e not in other['errors']]
    notes += ['only in the original: %s' % e for e in other['errors'] if e not in b['errors']]
    notes += list(differences(other['options'], b['options']))[:8]
    if other['drawing'] != b['drawing']:
        notes.append('drawing: ' + first_difference(other['drawing'], b['drawing']))
    return 'scripts differ' if same else 'options differ', notes, html


async def compare_all(cache, pattern, recapture, pictures):
    from playwright.async_api import async_playwright
    saved = cache / 'captured-full.json'
    if recapture or not saved.exists():
        check_demos.HOOK = HOOK.replace('value.slice(0, %d)' % MAX_ITEMS, 'value.slice()')
        assert check_demos.HOOK != HOOK
        saved.write_text(json.dumps(await check_demos.capture(cache, '')), encoding='utf-8')
    captured = json.loads(saved.read_text(encoding='utf-8'))
    repo, package = fetch(cache)
    files, limit, results = Files(cache, repo, package), asyncio.Semaphore(5), {}

    async def one(demo, index, chart):
        folder, name = demo.split('/')
        html = (repo / 'samples' / folder / 'demo' / name / 'demo.html').read_text(encoding='utf-8')
        own_code = ''
        if demo in OWN_CODE:
            source = (repo / 'samples' / folder / 'demo' / name / 'demo.js').read_text(encoding='utf-8')
            own_code = source[:source.index('const chart = ')]
        async with limit:
            try:
                for _ in range(ATTEMPTS):
                    result = await compare(browser, files, demo, chart, html, own_code)
                    if not result[0].endswith('differ'):
                        break
                if pictures and result[0].endswith('differ'):
                    path = pictures / ('%s-%s-%d.png' % (folder, name, index))
                    await save_pictures(browser, files, *result[2], path)
                    result[1].append('picture: %s' % path)
            except Exception as error:  # noqa: B902 (one demo must not stop the rest)
                result = 'failed', [str(error).splitlines()[0]]
        results[demo, index] = result[:2]

    async with async_playwright() as playwright:
        browser = await playwright.chromium.launch(channel=os.environ.get('BROWSER_CHANNEL'))
        await asyncio.gather(*(
            one(demo, index, chart) for demo, value in captured.items()
            if re.search(pattern, demo)
            for index, chart in enumerate(value['charts'])))
        await browser.close()
    return dict(sorted(results.items()))


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('pattern', nargs='?', default='', help='only compare demos matching this')
    parser.add_argument('--capture', action='store_true', help='run the demos again')
    parser.add_argument('--cache', type=Path, help='where to keep the downloaded files',
                        default=Path(tempfile.gettempdir()) / 'python-highcharts-demos')
    parser.add_argument('--pictures', type=Path, metavar='FOLDER',
                        help='save the original and Python chart side by side if they differ')
    args = parser.parse_args()
    if args.pictures:
        args.pictures.mkdir(parents=True, exist_ok=True)
    cache = args.cache / VERSION
    cache.mkdir(parents=True, exist_ok=True)

    results = asyncio.run(compare_all(
        cache, args.pattern, args.capture, args.pictures))
    counts = collections.Counter(result for result, notes in results.values())
    print('%d charts of %d demos: %s' % (len(results), len({demo for demo, i in results}), ', '.join(
        '%d %s' % (count, result) for result, count in counts.most_common())))
    for wanted in sorted(counts):
        print('\n%s' % wanted)
        for (demo, index), (result, notes) in results.items():
            if result == wanted and (notes or result != 'same'):
                print('  %s %d' % (demo, index))
                for note in notes:
                    print('      %.260s' % note)
    sys.exit(1 if set(counts) - {'same', "same with the demo's scripts"} else 0)


if __name__ == '__main__':
    main()
