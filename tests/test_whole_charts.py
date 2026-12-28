"""Problems that only showed when drawing Highcharts' demos. See tools/compare_demos.py."""
import json
import re

import pytest

from highcharts import Highchart, Highmap, Highstock

LABELS = '/modules/series-label.js'


def page_series(chart):
    text = re.search(r'var data = (.*)', chart.htmlcontent).group(1)
    return json.JSONDecoder().raw_decode(text)[0]


def test_series_without_a_name(chart_class):
    """Highcharts names them, such as after a column of a data table."""
    chart = chart_class()
    chart.add_data_set([1])
    chart.add_data_set([1], name='a')
    first, second = page_series(chart)
    assert 'name' not in first
    assert second['name'] == 'a'


def test_jsonp_series_without_a_name(chart_class):
    """They can load in any order, so Highcharts cannot number them."""
    chart = chart_class()
    chart.add_data_set([1])
    chart.add_data_from_jsonp('https://example.com/a.json')
    assert '"name": "Series 2"' in chart.htmlcontent


def test_no_group(chart_class, page_options):
    chart = chart_class()
    chart.set_dict_options({'title': None, 'xAxis': None, 'chart': None, 'lang': None})
    options = page_options(chart)
    assert options['title'] is None
    assert options['xAxis'] is None
    assert options['chart'] == {'renderTo': 'container'}


def test_group_after_none(chart_class, page_options):
    chart = chart_class()
    for title in ({'text': 'a', 'align': 'left'}, None, None, {'text': 'b'}):
        chart.set_options('title', title)
    assert page_options(chart)['title'] == {'text': 'b'}


@pytest.mark.parametrize('text, is_js', [
    ('var(--highcharts-color-0)', False),
    ('3px var(--highcharts-background-color)', False),
    ('url(https://www.highcharts.com/a.png)', False),
    ('Highcharts Icons', False),
    ('Highcharts.getOptions().colors[0]', True),
    ("(Highcharts.theme && Highcharts.theme.textColor) || 'gray'", True),
])
def test_javascript_in_style(chart_class, text, is_js):
    chart = chart_class()
    chart.set_options('title', {'style': {'color': text}})
    chart.set_options('chart', {'backgroundColor': text})
    expected = text if is_js else json.dumps(text)
    chart.buildcontent()
    assert '"color": %s}' % expected in chart.option
    assert '"backgroundColor": %s' % expected in chart.option


@pytest.mark.parametrize('options, script', [
    ({'chart': {'parallelCoordinates': True}}, '/modules/parallel-coordinates.js'),
    ({'chart': {'events': {'drilldown': 'function () {}'}}}, '/modules/drilldown.js'),
    ({'plotOptions': {'series': {'label': {'enabled': True}}}}, LABELS),
    ({'responsive': {'rules': [{'chartOptions': {
        'plotOptions': {'series': {'label': {'style': {}}}}}}]}}, LABELS),
    ({'plotOptions': {'series': {'dataSorting': {'enabled': True}}}}, '/modules/data-sorting.js'),
    ({'colors': [{'pattern': {'path': 'M 0 0'}}]}, '/modules/pattern-fill.js'),
], ids=lambda value: value if isinstance(value, str) else '')
def test_script_for_option(chart_class, options, script):
    assert script not in chart_class().htmlcontent
    chart = chart_class()
    chart.set_dict_options(options)
    for _ in range(2):
        assert chart.htmlcontent.count('"%s"' % (chart.cdn_url + script)) == 1


@pytest.mark.parametrize('kind, options, script', [
    ('scatter', {'cluster': {'enabled': True}}, '/modules/marker-clusters.js'),
    ('column', {'data': [{'y': 1, 'drilldown': 'a'}]}, '/modules/drilldown.js'),
    ('column', {'color': {'pattern': {'path': 'M 0 0'}}}, '/modules/pattern-fill.js'),
    ('line', {'label': {'style': {}}}, LABELS),
])
def test_script_for_series_option(chart_class, kind, options, script):
    chart = chart_class()
    if chart_class is Highmap:
        kind = 'mappoint'
    options = dict({'data': [1]}, **options)
    chart.add_data_set(options.pop('data'), kind, **options)
    assert '"%s"' % (chart.cdn_url + script) in chart.htmlcontent


def test_scripts_for_stock_options():
    chart = Highstock()
    chart.set_options('yAxis', [{'resize': {'enabled': True}}, {}])
    chart.add_data_set([1], lastPrice={'enabled': True})
    page = chart.htmlcontent
    assert '/modules/drag-panes.js"' in page
    assert '/modules/price-indicator.js"' in page


def test_no_script_for_option_that_is_off(chart_class):
    chart = chart_class()
    chart.set_options('plotOptions', {'series': {'label': {'enabled': False}}})
    chart.set_options('xAxis', {'plotLines': [{'value': 1, 'label': {'text': 'a'}}]})
    assert LABELS not in chart.htmlcontent


@pytest.mark.parametrize('kind, zooming, needed', [
    ('pie', {'type': 'xy'}, ['non-cartesian']),
    ('pie', {}, []),
    ('line', {'type': 'xy'}, []),
    ('line', {'type': 'xy', 'mouseWheel': {'enabled': True}}, ['mouse-wheel']),
    ('line', {'type': 'xy', 'mouseWheel': False}, []),
])
def test_scripts_for_zooming(kind, zooming, needed):
    chart = Highchart()
    chart.set_options('chart', {'zooming': zooming})
    chart.add_data_set([1], kind)
    assert re.findall(r'/modules/([\w-]+)-zoom\.js"', chart.htmlcontent) == needed


@pytest.mark.parametrize('cls', [Highmap, Highstock])
def test_mouse_wheel_is_included(cls):
    chart = cls()
    chart.set_options('chart', {'zooming': {'mouseWheel': {'enabled': True}}})
    assert 'mouse-wheel-zoom' not in chart.htmlcontent
