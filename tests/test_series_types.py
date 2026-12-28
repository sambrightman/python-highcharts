"""Tests for the series types and options in definitions.py."""
import pytest

from highcharts import Highchart, Highmap, Highstock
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


@pytest.mark.parametrize('title', ['', False], ids=repr)
def test_hidden_title(chart_class, page_options, title):
    chart = chart_class()
    for value in (title, {'text': 'a'}, title):
        chart.set_options('yAxis', {'title': value})
    assert page_options(chart)['yAxis'] == {'title': title}
    chart.set_options('yAxis', {'title': {'text': 'a'}})
    assert page_options(chart)['yAxis'] == {'title': {'text': 'a'}}


@pytest.mark.parametrize('group, options', [
    ('yAxis', {'title': 'text'}), ('legend', {'title': 3})], ids=str)
def test_wrong_value_for_group(chart_class, group, options):
    with pytest.warns(UserWarning, match='title'):
        chart_class().set_options(group, options)


def test_empty_series_name(chart_class):
    chart = chart_class()
    chart.add_data_set([1], name='')
    chart.add_data_set([1])
    assert [getattr(series, 'name', None) for series in chart.data_temp] == ['', None]


@pytest.mark.parametrize('cls, kind, options', [
    (Highchart, 'line', {'step': True}),
    (Highstock, 'line', {'step': 'center'}),
    (Highchart, 'treegraph', {'marker': {'width': '25%'}}),
    (Highmap, 'flowmap', {'growTowards': True}),
    (Highchart, 'area', {'depth': 9}),
    (Highchart, 'pie', {'colorByPoint': False}),
    (Highchart, 'scatter', {'colorByPoint': True, 'colors': ['red', 'blue']}),
    (Highchart, 'tilemap', {'colorByPoint': True}),
    (Highchart, 'treegraph', {'borderRadius': 9}),
    (Highchart, 'venn', {'colors': ['red', 'blue']}),
    (Highmap, 'map', {'states': {'select': {'dashStyle': 'Dash'}}}),
    (Highmap, 'mappoint', {'lineWidth': 2}),
    (Highstock, 'hlc', {'useOhlcData': True}),
    (Highstock, 'timeline', {'pointStart': '2026-01-01', 'pointIntervalUnit': 'year'}),
], ids=type_name)
def test_options_missing_from_the_definitions(page_options, cls, kind, options):
    chart = cls()
    chart.set_options('plotOptions', {kind: options})
    assert page_options(chart)['plotOptions'] == {kind: options}


@pytest.mark.parametrize('event', ['afterDrilldown', 'afterDrillUp'])
def test_drill_events(chart_class, event):
    chart = chart_class()
    chart.set_options('chart', {'events': {event: 'function () {}'}})
    assert '"%s": function () {}' % event in chart.htmlcontent


@pytest.mark.parametrize('halo', [0, False, True, 5, None, {'size': 5}], ids=repr)
def test_halo(chart_class, page_options, halo):
    """Highcharts takes anything here, and draws a halo if there is a size."""
    chart = chart_class()
    for value in (halo, {'opacity': 0.5}, None, halo):
        chart.set_options('plotOptions', {'series': {'states': {'hover': {'halo': value}}}})
    assert page_options(chart)['plotOptions']['series']['states']['hover'] == {'halo': halo}


def test_chart_wide_options_missing_from_the_definitions(chart_class, page_options):
    chart = chart_class()
    chart.set_dict_options({'tooltip': {'nodeFormat': 'a'}, 'chart': {'skipClone': True}})
    options = page_options(chart)
    assert options['tooltip'] == {'nodeFormat': 'a'}
    assert options['chart']['skipClone'] is True
