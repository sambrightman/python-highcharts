"""Draw charts with the real Highcharts."""
import urllib.request

import pytest

from highcharts import Highchart, Highmap, Highstock
from test_examples import EXAMPLES, example_name

DATA_URL = 'https://www.highcharts.com/samples/data/jsonp.php?filename=%s&callback=?'


def names(series):
    return sorted(s['name'] for s in series if not s['navigator'])


@pytest.mark.parametrize('path', EXAMPLES, ids=example_name)
def test_example(draw, cdn_url, run_example, path):
    assert draw(run_example(path))


@pytest.mark.parametrize('cls, kind, filename', [
    (Highchart, 'line', 'aapl-c.json'),
    (Highmap, 'heatmap', 'range.json'),
    (Highstock, 'line', 'aapl-c.json'),
])
def test_inline_and_jsonp_series(draw, cdn_url, cls, kind, filename):
    chart = cls()
    chart.add_data_set([[0, 1, 2], [1, 2, 3]], kind, 'inline')
    chart.add_data_from_jsonp(DATA_URL % filename, 'first', kind, 'A')
    chart.add_data_from_jsonp(DATA_URL % filename, 'second', kind, 'B')
    series = draw(chart)
    assert names(series) == ['A', 'B', 'inline']
    assert all(s['points'] for s in series)


@pytest.mark.parametrize('jsonp', [False, True], ids=['inline', 'jsonp'])
def test_one_navigator_series(draw, cdn_url, jsonp):
    chart = Highstock()
    chart.add_data_set([[1, 1], [2, 3], [3, 2]], name='inline')
    if jsonp:
        chart.add_data_from_jsonp(DATA_URL % 'aapl-c.json', name='A')
        chart.add_data_from_jsonp(DATA_URL % 'msft-c.json', name='B')
        chart.add_navi_series_from_jsonp()
    else:
        chart.add_navi_series([[1, 1], [2, 3], [3, 2]])
    series = draw(chart)
    assert names(series) == (['A', 'B', 'inline'] if jsonp else ['inline'])
    assert len([s for s in series if s['navigator']]) == 1


def test_offline_page(draw, cdn_url, chart_class):
    """Download the real scripts, then draw the chart without loading anything."""
    urllib.request.install_opener(urllib.request.build_opener())
    chart = chart_class(offline=True)
    chart.add_data_set([[0, 1, 2], [1, 2, 3]], 'heatmap' if chart_class is Highmap else 'line', 'A')
    assert names(draw(chart)) == ['A']
    assert ' src=' not in chart.htmlcontent


@pytest.mark.parametrize('kind', ['sma', 'stochastic'])
def test_indicator(draw, cdn_url, kind):
    chart = Highstock()
    data = [[day * 86400000, 10, 12 + day % 3, 9 - day % 2, 11] for day in range(40)]
    chart.add_data_set(data, 'ohlc', 'A', id='a')
    chart.add_data_set([], kind, 'indicator', linkedTo='a')
    indicator = [s for s in draw(chart) if s['name'] == 'indicator'][0]
    assert indicator['type'] == kind
    assert indicator['points']


def test_map_in_chart_options(draw, cdn_url):
    chart = Highmap()
    chart.add_JSsource('https://code.highcharts.com/mapdata/custom/world.js')
    chart.set_options('chart', {'map': 'custom/world'})
    chart.add_data_set([{'hc-key': 'us-al', 'value': 1}], 'map', 'A', joinBy='hc-key')
    assert draw(chart)[0]['points'] == 2
