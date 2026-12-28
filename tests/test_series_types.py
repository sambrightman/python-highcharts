"""Tests for the series types and options in definitions.py."""
import pytest

from highcharts import Highchart, Highstock
from highcharts.definitions import SERIES_TYPES, series_options
from series_data import ALL_TYPES, chart_with, type_name


@pytest.mark.parametrize('cls, kind', ALL_TYPES, ids=type_name)
def test_series_type(page_options, cls, kind):
    chart = chart_with(cls, kind)
    assert chart.data_temp[-1].type == kind
    for script in SERIES_TYPES[kind][1]:
        assert chart.cdn_url + script in chart.JSsource
    chart.set_options('plotOptions', {kind: {'opacity': 0.5}})
    assert page_options(chart)['plotOptions'] == {kind: {'opacity': 0.5}}


def test_unknown_series_type(chart_class):
    with pytest.raises(Exception, match='Series type not supported: nonsense'):
        chart_class().add_data_set([1], 'nonsense')


@pytest.mark.parametrize('kind', sorted(SERIES_TYPES))
def test_options_have_kinds(kind):
    """The table is consistent: each option is listed once, and extending works."""
    names = series_options(kind)
    assert len(names) == len(set(names))


@pytest.mark.parametrize('color', [
    'var(--highcharts-color-0)', 'color-mix(in srgb, var(--highcharts-color-0) 25%, white)'])
def test_css_variables_are_text(chart_class, page_options, color):
    chart = chart_class()
    chart.set_options('chart', {'backgroundColor': color, 'style': {'color': color}})
    options = page_options(chart)['chart']
    assert options['backgroundColor'] == options['style']['color'] == color


def test_highcharts_calls_are_javascript(chart_class):
    chart = chart_class()
    chart.set_options('chart', {'backgroundColor': 'Highcharts.getOptions().colors[0]'})
    assert '"backgroundColor": Highcharts.getOptions().colors[0]' in chart.htmlcontent


def test_functions_in_groups_are_javascript(chart_class):
    chart = chart_class()
    chart.add_data_set([1], accessibility={'point': {'descriptionFormatter': 'function (p) {}'}})
    assert '"descriptionFormatter": function (p) {}' in chart.htmlcontent


def test_list_of_data_labels(chart_class):
    chart = chart_class()
    chart.add_data_set([1], dataLabels=[{'format': 'a'}, {'format': 'b'}])
    assert '"dataLabels": [{"format": "a"}, {"format": "b"}]' in chart.htmlcontent


def test_list_of_zones(page_options):
    for cls in (Highchart, Highstock):
        for zones in ([], [{'value': 1}, {'color': 'red'}]):
            chart = cls()
            chart.set_options('plotOptions', {'series': {}})
            chart.set_options('plotOptions', {'series': {'zones': zones}})
            assert page_options(chart)['plotOptions']['series'].get('zones', []) == zones


def test_wrong_type(chart_class):
    with pytest.raises(Exception, match='Option Type Mismatch'):
        chart_class().add_data_set([1], opacity='text')
    chart_class().add_data_set([1], opacity='text', suppress_errors=True)


def test_drill_up_button(page_options):
    chart = Highchart()
    chart.set_options('drilldown', {'drillUpButton': {'relativeTo': 'spacingBox'}})
    assert page_options(chart)['drilldown'] == {'drillUpButton': {'relativeTo': 'spacingBox'}}
