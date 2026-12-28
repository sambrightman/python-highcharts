"""Tests for kinds of values that raised an error or were ignored."""
import datetime
import json
import re

import pytest

from highcharts import Highchart, Highmap, Highstock


def series(chart):
    """The series written to the page."""
    text = re.search(r'var data = (.*)', chart.htmlcontent).group(1)
    return json.JSONDecoder().raw_decode(text)[0]


@pytest.mark.parametrize('group, options', [
    ('yAxis', {'title': None}),
    ('yAxis', {'title': {'text': None}}),
    ('chart', {'backgroundColor': None}),
    ('legend', {'title': None}),
    ('plotOptions', {'series': {'marker': None}}),
    ('plotOptions', {'series': {'marker': {'lineColor': None}}}),
], ids=str)
def test_none_is_null(chart_class, page_options, group, options):
    chart = chart_class()
    chart.set_options(group, options)
    result = page_options(chart)[group]
    result.pop('renderTo', None)
    assert result == options


def test_none_can_be_replaced(chart_class, page_options):
    chart = chart_class()
    for title in (None, {'text': 'a'}, {'align': 'high'}, None):
        chart.set_options('yAxis', {'title': title})
        if title and 'align' in title:
            assert page_options(chart)['yAxis']['title'] == {'text': 'a', 'align': 'high'}
    assert page_options(chart)['yAxis']['title'] is None


@pytest.mark.parametrize('name', ['marker', 'tooltip', 'color'])
def test_none_in_series(chart_class, name):
    chart = chart_class()
    chart.add_data_set([1], **{name: None})
    assert series(chart)[0][name] is None


@pytest.mark.parametrize('cls, group', [
    (Highchart, 'pane'), (Highchart, 'colorAxis'), (Highmap, 'colorAxis')])
def test_lists_of_groups(page_options, cls, group):
    options = {'pane': [{'startAngle': 1}, {'startAngle': 2, 'background': None}],
               'colorAxis': [{'min': 1}, {'min': 2}]}[group]
    chart = cls()
    chart.set_options(group, options)
    assert page_options(chart)[group] == options


def test_pattern_fill(chart_class):
    color = {'pattern': {'path': 'M 0 0 L 9 9', 'width': 9}}
    chart = chart_class()
    chart.add_data_set([1], color=color)
    assert series(chart)[0]['color'] == color


def test_svg_options(page_options):
    chart = Highstock()
    chart.set_options('rangeSelector', {'buttonTheme': {'width': 60}})
    assert page_options(chart)['rangeSelector'] == {'buttonTheme': {'width': 60}}


def test_plot_options_for_all_map_series(page_options):
    chart = Highmap()
    chart.set_options('plotOptions', {'series': {'borderWidth': 2}})
    assert page_options(chart)['plotOptions'] == {'series': {'borderWidth': 2}}


@pytest.mark.parametrize('data', [
    [{'id': 'a', 'path': 'M 0 0 L 9 9'}, {'id': 'b', 'path': 'M 1 1 L 9 9'}],
    {'type': 'FeatureCollection', 'features': []},
], ids=['paths', 'geojson'])
def test_map_data(data):
    chart = Highmap()
    chart.add_data_set([], 'map', mapData=data)
    assert series(chart)[0]['mapData'] == data


DATE = datetime.datetime(2017, 3, 20)


@pytest.mark.parametrize('in_series', [True, False], ids=['series', 'plotOptions'])
def test_dates_in_zones(chart_class, in_series):
    chart = chart_class()
    zones = [{'value': DATE, 'color': 'red'}, {'color': 'blue'}]
    kind = 'heatmap' if chart_class is Highmap else 'line'
    if in_series:
        chart.add_data_set([], kind, zones=zones)
    else:
        chart.set_options('plotOptions', {kind: {'zones': zones}})
    assert '"value": Date.UTC(2017,2,20,' in chart.htmlcontent
