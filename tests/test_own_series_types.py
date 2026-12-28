"""Series types that the user's own JavaScript defines."""
import json
import re

import pytest

from highcharts import Highchart, Highmap, Highstock

SCRIPT = "Highcharts.seriesType('mine', '%s', {}, {});"
# Types that need a script of their own
BASES = {Highchart: 'dumbbell', Highstock: 'dumbbell', Highmap: 'flowmap'}


@pytest.fixture
def base(chart_class):
    return BASES[chart_class]


@pytest.fixture
def chart(chart_class, base):
    chart = chart_class()
    chart.add_series_type('mine', base, SCRIPT % base)
    return chart


def page_series(chart):
    text = re.search(r'var data = (.*)', chart.htmlcontent).group(1)
    return json.JSONDecoder().raw_decode(text)[0]


def test_own_type(chart, base):
    chart.add_data_set([1], 'mine', 'a', opacity=0.5)
    chart.add_data_set([1], base)
    own, normal = page_series(chart)
    assert own == {'type': 'mine', 'name': 'a', 'data': [1], 'opacity': 0.5}
    assert normal['type'] == base


def test_scripts_of_own_type(chart, base):
    """The base type is loaded before the script that extends it."""
    page = chart.htmlcontent
    assert page.index('/modules/%s.js"' % base) < page.index(SCRIPT % base)


@pytest.mark.parametrize('cls', [Highchart, Highmap])
def test_drilldown_to_own_type(cls):
    chart = cls()
    chart.add_series_type('mine', BASES[cls])
    chart.add_drilldown_data_set([1], 'mine', 'id')
    assert '"type": "mine"' in chart.htmlcontent


def test_plot_options_of_own_type(chart, page_options):
    chart.set_options('plotOptions', {'mine': {'opacity': 0.5}, 'series': {'opacity': 1}})
    chart.set_options('plotOptions', {'mine': {'color': 'red'}})
    assert page_options(chart)['plotOptions'] == {
        'mine': {'opacity': 0.5, 'color': 'red'}, 'series': {'opacity': 1}}


def test_unknown_options_of_own_type(chart):
    with pytest.warns(UserWarning, match='nonsense'):
        chart.add_data_set([1], 'mine', nonsense=1)
    with pytest.warns(UserWarning, match='mine series.*nonsense'):
        chart.set_options('plotOptions', {'mine': {'nonsense': 1}})


def test_own_type_based_on_own_type(chart):
    chart.add_series_type('other', 'mine')
    chart.add_data_set([1], 'other')
    assert page_series(chart)[0]['type'] == 'other'


def test_own_type_is_only_for_its_chart(chart, chart_class):
    with pytest.raises(Exception, match='Series type not supported: mine'):
        chart_class().add_data_set([1], 'mine')


@pytest.mark.parametrize('name, based_on, message', [
    ('mine', 'nonsense', 'not supported: nonsense'),
    ('mine', 'series', 'not supported: series'),
    ('series', 'series', 'already exists: series'),
    ('mappoint', 'mappoint', 'already exists: mappoint'),
])
def test_wrong_own_type(name, based_on, message):
    with pytest.raises(Exception, match=message):
        Highmap().add_series_type(name, based_on)
