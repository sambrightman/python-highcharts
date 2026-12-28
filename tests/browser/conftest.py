"""Fixtures for opening charts in a real browser.

These tests need playwright, a browser, and access to the CDN. By default they use
playwright's own Chromium. Set BROWSER_CHANNEL=chrome to use an installed Chrome.
"""
import json
import os
import re
import time

import pytest

import highcharts
from highcharts.cdn import DEFAULT_CDN_URL
from local_data import body_for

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
    sync_api = pytest.importorskip('playwright.sync_api')
    with sync_api.sync_playwright() as playwright:
        browser = playwright.chromium.launch(channel=os.environ.get('BROWSER_CHANNEL'))
        yield browser
        browser.close()


@pytest.fixture(params=[DEFAULT_CDN_URL, tested_cdn_url()], ids=lambda url: url.rsplit('/')[-1])
def cdn_url(request, monkeypatch):
    """Use the version that users get, then the one in package.json."""
    for module in (highcharts.highcharts, highcharts.highmaps, highcharts.highstock):
        name = module.__name__.rsplit('.')[-1]
        monkeypatch.setattr(getattr(module, name), 'DEFAULT_CDN_URL', request.param)
    return request.param


scripts = {}


def answer_script(route):
    """Download each script once, as CDNs may refuse clients that make many requests."""
    url = route.request.url
    if url not in scripts:
        for delay in (1, 5, None):
            response = route.fetch()
            if response.ok or delay is None:
                break
            time.sleep(delay)
        if not response.ok:
            return route.fulfill(status=response.status)
        scripts[url] = response.body()
    route.fulfill(content_type='text/javascript', body=scripts[url])


def answer(route):
    """Load scripts from their CDNs, and data from the local copies."""
    url = route.request.url
    if route.request.resource_type in ('stylesheet', 'image', 'font'):
        return route.fulfill(body='')  # only decoration in the examples
    if url.startswith(SCRIPT_HOSTS):
        return answer_script(route)
    try:
        body = body_for(url)
    except AssertionError:
        return route.abort()
    callback = re.search(r'[?&]callback=([^&]+)', url)
    if callback:
        body = body.replace('callback(', callback.group(1) + '(', 1)
    route.fulfill(content_type='text/javascript', body=body)


@pytest.fixture
def draw(browser, cdn_url):
    """Open a chart and return its series, failing on any error in the browser."""
    page = browser.new_page()
    errors = []
    page.on('pageerror', lambda error: errors.append('page error: %s' % error))
    page.on('console', lambda message: message.type in ('error', 'warning')
            and errors.append('console %s: %s %s' % (
                message.type, message.text, message.location['url'])))
    page.on('requestfailed', lambda request: errors.append('failed: %s' % request.url))

    def draw(chart, series_count=None):
        html = chart.htmlcontent
        page.route('**/*', answer)
        page.route(PAGE_URL, lambda route: route.fulfill(content_type='text/html', body=html))
        page.goto(PAGE_URL)
        count = len(chart.data_temp) if series_count is None else series_count
        try:
            page.wait_for_function(
                '''count => window.Highcharts && Highcharts.charts.some(chart => chart &&
                   chart.hasRendered && chart.series.length >= count)''', arg=count, timeout=10000)
        except Exception as error:
            errors.append(str(error).splitlines()[0])
        page.wait_for_load_state('networkidle')
        assert errors == []
        return page.evaluate('''() => Highcharts.charts.find(Boolean).series.map(series => ({
            name: series.name, type: series.type, points: (series.points || []).length,
            navigator: series.options.className === 'highcharts-navigator-series'}))''')

    yield draw
    page.close()
