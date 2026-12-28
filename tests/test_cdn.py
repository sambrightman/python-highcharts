"""Tests for where pages load their scripts from."""
import re

import pytest

from highcharts import Highchart, Highmap, Highstock
from highcharts.cdn import DEFAULT_CDN_URL

CORE = {Highchart: 'highcharts.js', Highmap: 'highmaps.js', Highstock: 'highstock.js'}


def highcharts_scripts(chart):
    """Script URLs in the page, except jQuery's."""
    urls = re.findall(r'<script[^>]* src="([^"]+)"', chart.htmlcontent)
    return [url for url in urls if 'jquery' not in url]


def with_treemap(**kwargs):
    chart = Highchart(**kwargs)
    chart.add_data_set([{'name': 'a', 'value': 1}], 'treemap')
    return chart


def with_3d(**kwargs):
    chart = Highchart(**kwargs)
    chart.set_options('chart', {'options3d': {'enabled': True}})
    return chart


def with_drilldown(cls, kind):
    def create(**kwargs):
        chart = cls(**kwargs)
        chart.add_drilldown_data_set([], kind, 'more')
        return chart
    return create


CHARTS = [
    pytest.param(Highchart, id='Highchart'),
    pytest.param(Highmap, id='Highmap'),
    pytest.param(Highstock, id='Highstock'),
    pytest.param(with_treemap, id='treemap'),
    pytest.param(with_3d, id='3d'),
    pytest.param(with_drilldown(Highchart, 'column'), id='chart drilldown'),
    pytest.param(with_drilldown(Highmap, 'map'), id='map drilldown'),
]


@pytest.mark.parametrize('create', CHARTS)
@pytest.mark.parametrize('kwargs, base', [
    ({}, DEFAULT_CDN_URL),
    ({'cdn_url': 'https://example.com/highcharts'}, 'https://example.com/highcharts'),
    ({'cdn_url': 'https://example.com/highcharts/'}, 'https://example.com/highcharts'),
], ids=['default', 'custom', 'trailing slash'])
def test_scripts_come_from_one_place(create, kwargs, base):
    scripts = highcharts_scripts(create(**kwargs))
    assert scripts
    assert [url for url in scripts if not re.match(re.escape(base) + r'/\w', url)] == []


def test_core_is_loaded_once(chart_class):
    """highmaps.js and highstock.js include highcharts.js, which must not be loaded twice."""
    names = [url[len(DEFAULT_CDN_URL) + 1:] for url in highcharts_scripts(chart_class())]
    assert [name for name in names if name in CORE.values()] == [CORE[chart_class]]


def test_default_fixes_only_the_major_version():
    assert re.search(r'@\d+$', DEFAULT_CDN_URL)


@pytest.mark.parametrize('create', CHARTS)
def test_scripts_are_loaded_once(create):
    """Reading htmlcontent builds the page, so do that more than once."""
    chart = create()
    chart.htmlcontent
    scripts = highcharts_scripts(chart)
    assert sorted(scripts) == sorted(set(scripts))
