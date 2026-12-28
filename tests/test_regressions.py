"""Tests for code that used names that did not exist."""
import datetime
import json

import pytest

from highcharts.highmaps import highmap_helper
from highcharts.highstock import highstock_helper


def test_several_axes(chart_class, page_options):
    chart = chart_class()
    chart.set_options('yAxis', [{'min': 1}, {'min': 2, 'opposite': True}])
    assert page_options(chart)['yAxis'] == [{'min': 1}, {'min': 2, 'opposite': True}]


@pytest.mark.parametrize('first, second', [
    ({'relativeTo': 'plot'}, {'position': {'x': 10}}),
    ({'position': {'x': 10}}, {'relativeTo': 'plot'}),
], ids=['add an object', 'add a value'])
def test_options_can_be_set_in_steps(chart_class, page_options, first, second):
    chart = chart_class()
    chart.set_options('chart', {'resetZoomButton': first})
    chart.set_options('chart', {'resetZoomButton': second})
    assert page_options(chart)['chart']['resetZoomButton'] == {
        'relativeTo': 'plot', 'position': {'x': 10}}


@pytest.mark.parametrize('helper', [highmap_helper, highstock_helper],
                         ids=['highmaps', 'highstock'])
def test_loaded_times_are_utc(helper):
    loaded = json.loads('["Date.UTC(2020,0,2,3,4,5)"]', cls=helper.JSONPDecoder)[0]
    assert loaded.utcoffset() == datetime.timedelta(0)
    assert loaded.dst() == datetime.timedelta(0)
    assert loaded.replace(tzinfo=None) == datetime.datetime(2020, 1, 2, 3, 4, 5)
