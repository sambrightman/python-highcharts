"""Tests for the options and series types added on this fork in 2020."""
import datetime
import json

import pytest

from highcharts import Highchart, Highmap, Highstock
from highcharts.highcharts import highchart_types
from highcharts.highmaps import highmap_types
from highcharts.highstock import highstock_types

# Each kind of chart with a series type it supports
SERIES = [(Highchart, 'line'), (Highmap, 'heatmap'), (Highstock, 'line')]
SERIES_OPTIONS = [(highchart_types, 'line'), (highmap_types, 'heatmap'), (highstock_types, 'line')]


def built_options(chart, section, options, attribute='option'):
    chart.set_options(section, options)
    chart.buildcontent()
    return json.loads(getattr(chart, attribute))[section]


def built_series(chart, series_type, data, **kwargs):
    chart.add_data_set(data, series_type, name='S', **kwargs)
    chart.buildcontent()
    return json.loads(chart.data)[0]


@pytest.mark.parametrize('section, options', [
    ('boost', {'enabled': True, 'allowForce': False, 'seriesThreshold': 5,
               'useGPUTranslations': True, 'usePreallocated': True}),
    ('chart', {'panning': True, 'panKey': 'shift'}),
    ('chart', {'panning': {'enabled': True, 'type': 'xy'}}),
])
def test_options(chart_class, section, options):
    built = built_options(chart_class(), section, options)
    assert {key: built[key] for key in options} == options


@pytest.mark.parametrize('section, options', [
    ('rangeSelector', {'floating': True, 'x': 3, 'y': -4}),
    ('tooltip', {'split': True}),
])
def test_stock_options(section, options):
    built = built_options(Highstock(), section, options)
    assert {key: built[key] for key in options} == options


def test_download_svg_label(chart_class):
    built = built_options(chart_class(), 'lang', {'downloadSVG': 'Save'}, 'setoption')
    assert built['downloadSVG'] == 'Save'


@pytest.mark.parametrize('cls', [Highchart, Highstock])
def test_plot_line_dash_style(cls):
    built = built_options(cls(), 'yAxis', {'plotLines': [{'value': 1, 'dashStyle': 'dash'}]})
    assert built['plotLines'][0]['dashStyle'] == 'dash'


@pytest.mark.parametrize('cls', [Highchart, Highstock])
def test_plot_line_datetime(cls):
    chart = cls()
    chart.set_options('xAxis', {'plotLines': [{'value': datetime.datetime(2020, 7, 21)}]})
    chart.buildcontent()
    assert 'Date.UTC(2020,6,21' in chart.option


def test_boost_script_is_last(chart_class):
    assert chart_class().JSsource[-1].endswith('/modules/boost.js')


def test_wordcloud_script():
    assert any(source.endswith('/modules/wordcloud.js') for source in Highchart().JSsource)


def test_add_single_script(chart_class):
    chart = chart_class()
    chart.add_JSsource('https://example.com/x.js')
    assert chart.JSsource[-1] == 'https://example.com/x.js'


@pytest.mark.parametrize('cls, kind', SERIES)
def test_boost_series_options(cls, kind):
    built = built_series(cls(), kind, [[0, 1]], boostThreshold=10, boostBlending='add')
    assert (built['boostThreshold'], built['boostBlending']) == (10, 'add')


@pytest.mark.parametrize('cls, kind, colors', [
    (Highchart, 'areasplinerange', {'negativeColor': 'red', 'negativeFillColor': 'blue'}),
    (Highmap, 'heatmap', {'negativeColor': 'red'}),
    (Highstock, 'candlestick', {'negativeColor': 'red'}),
])
def test_negative_colors(cls, kind, colors):
    built = built_series(cls(), kind, [[0, 1, 2]], **colors)
    assert {key: built[key] for key in colors} == colors


def test_wordcloud():
    built = built_series(Highchart(), 'wordcloud', [{'name': 'python', 'weight': 3}])
    assert (built['type'], built['data'][0]['weight']) == ('wordcloud', 3)


def test_sma():
    built = built_series(Highstock(), 'sma', [], linkedTo='main', params={'period': 5})
    assert (built['linkedTo'], built['params']) == ('main', {'period': 5})


def test_flags_allow_overlap():
    built = built_series(Highstock(), 'flags', [{'x': 1, 'title': 'A'}], allowOverlapX=True)
    assert built['allowOverlapX'] is True


@pytest.mark.parametrize('types, kind', SERIES_OPTIONS)
def test_mismatch_reports_expected_types(types, kind):
    """Several allowed types are held in a tuple, which used to break "%"."""
    with pytest.raises(types.OptionTypeError) as caught:
        types.SeriesOptions(kind, color=5)
    assert 'Expected' in str(caught.value)


@pytest.mark.parametrize('types, kind', SERIES_OPTIONS)
def test_suppress_errors(types, kind):
    types.SeriesOptions(kind, suppress_errors=True, color=5)


@pytest.mark.parametrize('cls, kind', SERIES)
def test_suppress_errors_is_not_written_to_the_page(cls, kind):
    assert 'suppress_errors' not in built_series(cls(), kind, [[0, 1]])
