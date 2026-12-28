"""Tests for groups of options that are passed to Highcharts as they are."""
import re

import pytest

from highcharts import Highchart, Highmap, Highstock
from highcharts.passthrough import FREE_GROUPS, GROUP_SCRIPTS


@pytest.mark.parametrize('group', FREE_GROUPS)
def test_group(chart_class, page_options, group):
    chart = chart_class()
    chart.set_options(group, {'a': {'b': 1}, 'c': 1})
    chart.set_options(group, {'a': {'d': [2]}, 'c': None})
    assert page_options(chart)[group] == {'a': {'b': 1, 'd': [2]}, 'c': None}
    if group in GROUP_SCRIPTS:
        assert chart.cdn_url + GROUP_SCRIPTS[group] in chart.JSsource


@pytest.mark.parametrize('cls, group', [(Highmap, 'mapView'), (Highstock, 'colorAxis')])
def test_group_of_one_chart(page_options, cls, group):
    chart = cls()
    chart.set_dict_options({group: {'a': 1}})
    assert page_options(chart)[group] == {'a': 1}


def test_list_of_annotations(chart_class, page_options):
    chart = chart_class()
    chart.set_options('annotations', [{'labels': []}])
    assert page_options(chart)['annotations'] == [{'labels': []}]


def test_functions_are_javascript(chart_class):
    """Only whole functions, as other text can mention functions or Highcharts."""
    chart = chart_class()
    chart.set_options('accessibility', {'point': {
        'descriptionFormatter': 'function (point) {\n  return point.y;\n}'}})
    chart.set_options('caption', {'text': 'The function of Highcharts.com'})
    page = chart.htmlcontent
    assert re.search(r'"descriptionFormatter": function \(point\) \{', page)
    assert '"text": "The function of Highcharts.com"' in page


@pytest.mark.parametrize('group, options', [
    ('chart', {'zooming': {'type': 'x'}, 'plotBorderRadius': 5, 'styledMode': True,
               'scrollablePlotArea': {'minWidth': 700}}),
    ('tooltip', {'format': '{y}', 'outside': True, 'fixed': True}),
    ('xAxis', {'visible': False, 'accessibility': {'description': 'a'}}),
    ('yAxis', {'visible': False, 'accessibility': {'description': 'a'}}),
    ('plotOptions', {'series': {'states': {'inactive': {'enabled': False}}}}),
], ids=lambda value: value if isinstance(value, str) else '')
def test_new_options(chart_class, page_options, group, options):
    chart = chart_class()
    chart.set_options(group, options)
    result = page_options(chart)[group]
    result.pop('renderTo', None)
    assert result == options


def test_render_event(chart_class):
    chart = chart_class()
    chart.set_options('chart', {'events': {'render': 'function () {}'}})
    assert '"render": function () {}' in chart.htmlcontent


def test_pane_inner_size(page_options):
    chart = Highchart()
    chart.set_options('pane', {'innerSize': '20%', 'size': '80%'})
    assert page_options(chart)['pane'] == {'innerSize': '20%', 'size': '80%'}
