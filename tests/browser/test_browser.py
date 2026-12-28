"""Draw charts with the real Highcharts."""
import datetime
import urllib.request

import pytest

from highcharts import Highchart, Highmap, Highstock
from series_data import ALL_TYPES, PRICES, chart_with, type_name
from test_examples import EXAMPLES, NOTEBOOKS, example_name

DATA_URL = 'https://example.com/jsonp?filename=%s&callback=?'


def names(series):
    return sorted(s['name'] for s in series if not s['navigator'])


@pytest.mark.parametrize('path', EXAMPLES, ids=example_name)
def test_example(draw, cdn_url, run_example, path):
    assert draw(run_example(path))


@pytest.mark.parametrize('path', NOTEBOOKS, ids=example_name)
def test_notebook(draw, cdn_url, run_notebook, path):
    assert draw(run_notebook(path), in_frame=True)


def test_map_drilldown_example(draw, cdn_url, run_notebook):
    """Clicking a state loads its map. The first map is the same after going back."""
    path = [path for path in NOTEBOOKS if path.endswith('map-drilldown.ipynb')][0]
    draw(run_notebook(path), in_frame=True)
    position = """() => {
        const {a, d, e, f} = Highcharts.charts[0].series[0].points[0].graphic.element.getScreenCTM();
        return [a, d, e, f].map(Math.round);  // d is negative if it is upside down
    }"""
    before = draw.frame.evaluate(position)
    draw.frame.click('.highcharts-point.highcharts-key-us-ak')
    draw.frame.wait_for_function("Highcharts.charts[0].series[0].name === 'Alaska'", timeout=5000)
    draw.page.wait_for_timeout(1000)  # for the animations
    draw.frame.evaluate('Highcharts.charts[0].drillUp()')
    draw.frame.wait_for_function("Highcharts.charts[0].series[0].name === 'USA'", timeout=5000)
    draw.page.wait_for_timeout(1000)
    assert draw.frame.evaluate(position) == before
    assert draw.errors == []


def test_heatmap_example(draw, cdn_url, run_example):
    path = [path for path in EXAMPLES if path.endswith('heatmap.py')][0]
    assert draw(run_example(path))[0]['type'] == 'heatmap'


@pytest.mark.parametrize('cls, kind', [(Highchart, 'pie'), (Highstock, 'column'), (Highmap, 'pie')])
def test_3d_in_a_frame(draw, cdn_url, cls, kind):
    """A # in a color does not cut the page short."""
    chart = cls()
    chart.set_options('chart', {'options3d': {'enabled': True, 'alpha': 45}})
    chart.set_options('colors', ['#ff0000'])
    chart.add_data_set([[1, 1], [2, 2]], kind, 'A')
    assert names(draw(chart, in_frame=True)) == ['A']
    assert draw.frame.evaluate('Highcharts.charts[0].series[0].points[0].color') == '#ff0000'


@pytest.mark.parametrize('in_frame', [False, True], ids=['page', 'frame'])
@pytest.mark.parametrize('percent, width', [('100%', 1000), ('50%', 500)])
def test_width_in_percent(draw, cdn_url, chart_class, in_frame, percent, width):
    chart = chart_class()
    chart.set_options('chart', {'width': percent, 'height': 300})
    chart.add_data_set([[0, 1, 2], [1, 2, 3]], 'heatmap' if chart_class is Highmap else 'line', 'A')
    draw.page.set_viewport_size({'width': 1000 + (16 if in_frame else 0), 'height': 600})
    assert names(draw(chart, in_frame=in_frame)) == ['A']  # 16 is the margins around a frame
    assert draw.frame.evaluate('Highcharts.charts[0].chartWidth') == width


@pytest.mark.parametrize('cls', [Highchart, Highstock])
def test_dates_in_zones(draw, cdn_url, cls):
    chart = cls()
    start = datetime.datetime(2017, 3, 1)
    chart.set_options('xAxis', {'type': 'datetime'})
    chart.add_data_set([[start + datetime.timedelta(day), day] for day in range(9)], 'line', 'A',
                       zoneAxis='x', zones=[
                           {'value': start + datetime.timedelta(4), 'color': 'red'}, {'color': 'blue'}])
    draw(chart)
    assert draw.page.evaluate(
        'Highcharts.charts[0].series[0].points.map(point => point.color)'
    ) == ['red'] * 4 + ['blue'] * 5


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


def test_groups_of_options(draw, cdn_url, chart_class):
    """The scripts that the groups need load without errors."""
    chart = chart_class()
    chart.add_data_set([[0, 1, 2], [1, 2, 3]], 'heatmap' if chart_class is Highmap else 'line', 'A')
    chart.set_dict_options({
        'accessibility': {'description': 'a'},
        'annotations': [{'labels': [{'point': {'x': 9, 'y': 9}, 'text': 'a'}]}],
        'caption': {'text': 'a'},
        'colorAxis': {'min': 0},
        'responsive': {'rules': [{'condition': {'maxWidth': 9999},
                                  'chartOptions': {'legend': {'enabled': False}}}]},
        'sonification': {'duration': 1000},
        'time': {'timezone': 'Europe/London'},
    })
    assert names(draw(chart)) == ['A']
    assert draw.page.evaluate('''() => {
        const chart = Highcharts.charts.find(Boolean);
        return [chart.annotations.length, chart.colorAxis.length, !!chart.sonification,
                chart.legend.options.enabled, chart.caption.textStr];
    }''') == [1, 1, True, False, 'a']


def test_data_from_a_table(draw, cdn_url):
    chart = Highchart()
    chart.set_options('data', {'csv': 'x,A\n1,2\n2,3'})
    assert names(draw(chart, series_count=1)) == ['A']


@pytest.mark.parametrize('palette, color', [
    ({}, 'rgb(20, 20, 20)'), ({'colorScheme': 'light'}, 'rgb(255, 255, 255)')], ids=['dark', 'light'])
def test_dark_mode(draw, cdn_url, chart_class, palette, color):
    """Charts follow the system's dark mode, unless they are told not to."""
    chart = chart_class()
    chart.set_options('palette', palette)
    chart.add_data_set([[0, 1, 2], [1, 2, 3]], 'heatmap' if chart_class is Highmap else 'line', 'A')
    draw.page.emulate_media(color_scheme='dark')
    draw(chart)
    assert draw.page.evaluate(
        "getComputedStyle(document.querySelector('.highcharts-background')).fill") == color


def test_map_view(draw, cdn_url):
    chart = Highmap()
    chart.set_options('mapView', {'projection': {'name': 'Miller'}})
    chart.add_data_set([], 'map', 'A', mapData=[{'path': 'M 0 0 L 9 9 L 9 0 Z', 'name': 'a'}])
    assert names(draw(chart)) == ['A']
    assert draw.page.evaluate(
        '() => Highcharts.charts.find(Boolean).mapView.projection.options.name') == 'Miller'


@pytest.mark.parametrize('cls, kind', ALL_TYPES, ids=type_name)
def test_series_type(draw, cdn_url, cls, kind):
    series = [s for s in draw(chart_with(cls, kind)) if s['name'] == 'tested']
    # Some have names such as linearRegression when they are drawn
    assert [s['type'].lower() for s in series] == [kind]
    assert series[0]['points'] or kind == 'tiledwebmap'  # its tiles are not points


@pytest.mark.parametrize('title', [None, False, ''], ids=repr)
def test_hidden_axis_title(draw, cdn_url, chart_class, title):
    chart = chart_class()
    chart.add_data_set([[0, 1, 2]], 'heatmap' if chart_class is Highmap else 'line', 'A')
    chart.set_options('yAxis', {'title': title})
    draw(chart)
    assert not draw.page.evaluate(
        '() => (Highcharts.charts.find(Boolean).yAxis[0].axisTitle || {}).textStr')


@pytest.mark.parametrize('annotations', [False, True], ids=['alone', 'with annotations'])
def test_stock_tools(draw, cdn_url, annotations):
    """The toolbar is drawn, and its buttons and the events of the bindings work."""
    chart = Highstock()
    chart.add_data_set(PRICES, 'ohlc', 'A', id='a')
    if annotations:
        chart.set_options('annotations', [{'labels': [{'point': {'x': 9, 'y': 9}, 'text': 'a'}]}])
    chart.set_options('stockTools', {'gui': {'enabled': True}})
    chart.set_options('navigation', {'events': {
        'selectButton': 'function (event) { window.selected = event.button.className; }'}})
    draw(chart)
    draw.page.click('.highcharts-stocktools-toolbar .highcharts-label-annotation button')
    assert 'highcharts-label-annotation' in draw.page.evaluate('window.selected')


@pytest.mark.parametrize('cls, base', [
    (Highchart, 'columnrange'), (Highstock, 'columnrange'), (Highmap, 'mappoint')])
def test_own_series_type(draw, cdn_url, cls, base):
    chart = cls()
    chart.add_series_type('mine', base, """
        const data = 0, chart = 0, option = 0;  // the page has these too
        Highcharts.seriesType('mine', '%s', {}, {
            drawPoints: function () { window.drawn = this.options.opacity; }
        });""" % base)
    data = [{'x': 1, 'y': 1}] if cls is Highmap else [[1, 2], [2, 4]]
    chart.set_options('plotOptions', {'mine': {'opacity': 0.5}})
    chart.add_data_set(data, 'mine', 'a')
    series = draw(chart)[0]
    assert series['type'] == 'mine'
    assert series['points'] == len(data)
    assert draw.page.evaluate('window.drawn') == 0.5
