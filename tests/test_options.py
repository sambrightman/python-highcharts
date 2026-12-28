"""Tests for options that were missing from the lists of allowed options."""
import json
import re

import pytest

from highcharts import Highmap, Highstock


def page_options(chart):
    """The options object written to the page."""
    text = re.search(r'var option = (.*)', chart.htmlcontent).group(1)
    return json.JSONDecoder().raw_decode(text)[0]


@pytest.mark.parametrize('value', [
    '%H:%M',
    ['%H:%M', '%H:%M', '-%H:%M'],
    {'main': '%H:%M'},
], ids=['string', 'list', 'dict'])
def test_date_time_label_formats(chart_class, value):
    chart = chart_class()
    chart.set_options('tooltip', {'dateTimeLabelFormats': {'hour': value}})
    assert page_options(chart)['tooltip']['dateTimeLabelFormats'] == {'hour': value}


@pytest.mark.parametrize('value', [True, {'snap': False, 'color': 'red'}], ids=['bool', 'dict'])
@pytest.mark.parametrize('axis', ['xAxis', 'yAxis'])
def test_crosshair(chart_class, axis, value):
    chart = chart_class()
    chart.set_options(axis, {'crosshair': value})
    assert page_options(chart)[axis]['crosshair'] == value


@pytest.mark.parametrize('value', [False, [-45, -90]], ids=['off', 'angles'])
def test_label_auto_rotation(chart_class, value):
    chart = chart_class()
    chart.set_options('xAxis', {'labels': {'autoRotation': value}})
    assert page_options(chart)['xAxis']['labels']['autoRotation'] == value


@pytest.mark.parametrize('value', ['custom/world', {'type': 'FeatureCollection', 'features': []}],
                         ids=['name', 'geojson'])
def test_map_in_chart_options(value):
    chart = Highmap()
    chart.set_options('chart', {'map': value})
    assert page_options(chart)['chart']['map'] == value


def test_range_selector():
    selector = {'dropdown': 'always', 'buttons': [
        {'type': 'month', 'count': 1, 'text': '1m',
         'dataGrouping': {'forced': True, 'units': [['day', [1]]]}}]}
    chart = Highstock()
    chart.set_options('rangeSelector', selector)
    assert page_options(chart)['rangeSelector'] == selector


@pytest.mark.parametrize('kind, scripts', [
    ('sma', ['indicators/indicators.js']),
    ('stochastic', ['indicators/indicators.js', 'indicators/stochastic.js']),
])
def test_indicators_load_their_scripts(kind, scripts):
    chart = Highstock()
    chart.add_data_set([[1, 2, 3, 1, 2]], 'ohlc', 'A', id='a')
    chart.add_data_set([], kind, linkedTo='a', params={'period': 5})
    assert chart.JSsource[-len(scripts):] == [chart.cdn_url + '/' + s for s in scripts]
