"""Fixtures for opening charts in a real browser.

These tests need tests/requirements.txt, a browser, and access to the CDN. By default they use
playwright's own Chromium. Set BROWSER_CHANNEL=chrome to use an installed Chrome.

Without the tools they fail, because skipped tests are easy to miss. To leave them out,
use --ignore=tests/browser. The tools are imported in the fixtures so that the other
tests still run.
"""
import hashlib
import json
import os
import re
import time
import urllib.request

import pytest

import highcharts
from highcharts.cdn import DEFAULT_CDN_URL
from local_data import body_for

# Contour charts use WebGPU. Without a graphics adapter, as in CI, Chrome logs this and
# Highcharts leaves their colors out.
NO_GPU = 'No available adapters.'
PAGE_URL = 'http://localhost/chart.html'
PACKAGE_JSON = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'package.json')
SCRIPT_HOSTS = ('https://cdn.jsdelivr.net/npm/highcharts@', 'https://ajax.googleapis.com/',
                'https://cdnjs.cloudflare.com/')


def tested_cdn_url():
    with open(PACKAGE_JSON) as f:
        version = json.load(f)['dependencies']['highcharts']
    return DEFAULT_CDN_URL.rsplit('@', 1)[0] + '@' + version


@pytest.fixture(scope='session')
def browser():
    from playwright import sync_api
    with sync_api.sync_playwright() as playwright:
        browser = playwright.chromium.launch(
            channel=os.environ.get('BROWSER_CHANNEL'),
            # Without this, Chrome logs a warning when a page loads the sonification module
            args=['--autoplay-policy=no-user-gesture-required'])
        yield browser
        browser.close()


@pytest.fixture(params=[DEFAULT_CDN_URL, tested_cdn_url()], ids=lambda url: url.rsplit('/')[-1])
def cdn_url(request, monkeypatch):
    """Use the version that users get, then the one in package.json."""
    for module in (highcharts.highcharts, highcharts.highmaps, highcharts.highstock):
        name = module.__name__.rsplit('.')[-1]
        monkeypatch.setattr(getattr(module, name), 'DEFAULT_CDN_URL', request.param)
    return request.param


def download(url):
    """Return the status and content of a URL, after a few tries if there is an error."""
    # Not playwright's route.fetch(), which can start answering another request while
    # it waits. That could take a second lock, and make two workers wait for each other.
    opener = urllib.request.build_opener()  # the installed one serves local data
    request = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    for delay in (1, 5, None):
        try:
            return 200, opener.open(request, timeout=20).read()
        except OSError as error:  # includes HTTPError
            status = getattr(error, 'code', 502)
        if delay:
            time.sleep(delay)
    return status, b''


@pytest.fixture(scope='session')
def get_script(tmp_path_factory):
    """Return a function that downloads each script once per test run.

    CDNs may refuse clients that make many requests, so pytest-xdist's workers share
    the results, including errors."""
    import filelock
    folder = tmp_path_factory.getbasetemp()
    if 'PYTEST_XDIST_WORKER' in os.environ:
        folder = folder.parent  # each worker has its own folder in the run's folder
    results = {}

    def get_script(url):
        if url not in results:
            path = folder / ('script-' + hashlib.sha256(url.encode()).hexdigest())
            with filelock.FileLock(str(path) + '.lock'):
                if not path.exists():
                    status, body = download(url)
                    path.write_bytes(b'%d\n%s' % (status, body))
            status, body = path.read_bytes().split(b'\n', 1)
            results[url] = int(status), body
        return results[url]

    return get_script


def answer(route, get_script):
    """Load scripts from their CDNs, and data from the local copies."""
    url = route.request.url
    if route.request.resource_type in ('stylesheet', 'image', 'font'):
        return route.fulfill(body='')  # only decoration in the examples
    if url.startswith(SCRIPT_HOSTS):
        status, body = get_script(url)
        return route.fulfill(status=status, content_type='text/javascript', body=body)
    try:
        body = body_for(url)
    except AssertionError:
        return route.abort()
    callback = re.search(r'[?&]callback=([^&]+)', url)
    if callback:
        body = body.replace('callback(', callback.group(1) + '(', 1)
    route.fulfill(content_type='text/javascript', body=body)


@pytest.fixture
def draw(browser, cdn_url, get_script):
    """Open a chart and return its series, failing on any error in the browser."""
    page = browser.new_page()
    errors = []
    page.on('pageerror', lambda error: errors.append('page error: %s' % error))
    page.on('console', lambda message: message.type in ('error', 'warning')
            and message.text != NO_GPU
            and errors.append('console %s: %s %s' % (
                message.type, message.text, message.location['url'])))
    page.on('requestfailed', lambda request: errors.append('failed: %s' % request.url))

    def draw(chart, series_count=None, in_frame=False):
        """in_frame shows the chart like a notebook does."""
        html = '<!DOCTYPE html>' + chart.iframe if in_frame else chart.htmlcontent
        page.route('**/*', lambda route: answer(route, get_script))
        page.route(PAGE_URL, lambda route: route.fulfill(content_type='text/html', body=html))
        page.goto(PAGE_URL)
        draw.frame = page.frames[-1]  # the page itself, if it has no other
        count = len(chart.data_temp) if series_count is None else series_count
        try:
            draw.frame.wait_for_function(
                '''count => window.Highcharts && Highcharts.charts.some(chart => chart &&
                   chart.hasRendered && chart.series.length >= count)''', arg=count, timeout=10000)
        except Exception as error:
            errors.append(str(error).splitlines()[0])
        page.wait_for_load_state('networkidle')
        assert errors == []
        return draw.frame.evaluate('''() => Highcharts.charts.find(Boolean).series.map(series => ({
            name: series.name, type: series.type, points: (series.points || []).length,
            navigator: series.options.className === 'highcharts-navigator-series'}))''')

    draw.page = page
    draw.errors = errors
    yield draw
    page.close()
