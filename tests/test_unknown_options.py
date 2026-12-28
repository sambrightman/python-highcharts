"""Tests for the warning about series options that are not written to the page."""
import warnings

import pytest

from highcharts import Highchart, Highmap, Highstock


def add_series(chart, **options):
    chart.add_data_set([1], **options)


def add_drilldown(chart, **options):
    chart.add_drilldown_data_set([1], 'map' if isinstance(chart, Highmap) else 'column', 'a',
                                 **options)


def add_plot_options(chart, **options):
    chart.set_options('plotOptions', {'series': {}})
    chart.set_options('plotOptions', {'series': options})


def add_first_plot_options(chart, **options):
    chart.set_options('plotOptions', {'series': options})


ADDERS = [(cls, add) for cls in (Highchart, Highmap, Highstock)
          for add in (add_series, add_drilldown, add_plot_options, add_first_plot_options)
          if hasattr(cls, 'add_drilldown_data_set') or add is not add_drilldown]
all_adders = pytest.mark.parametrize(
    'cls, add', ADDERS, ids=['%s-%s' % (cls.__name__, add.__name__) for cls, add in ADDERS])


@all_adders
def test_unknown_option(cls, add):
    chart = cls()
    with pytest.warns(UserWarning, match='nonsense') as record:
        add(chart, nonsense=1, visible=True)
    assert len(record) == 1
    assert record[0].filename == __file__.replace('.pyc', '.py')
    assert 'nonsense' not in chart.htmlcontent


@pytest.mark.parametrize('options', [
    {'visible': True}, {'nonsense': 1, 'suppress_errors': True}], ids=['known', 'suppressed'])
@all_adders
def test_no_warning(cls, add, options):
    with warnings.catch_warnings():
        warnings.simplefilter('error')
        add(cls(), **options)


def test_map_data_options():
    with pytest.warns(UserWarning, match='nonsense') as record:
        Highmap().add_map_data({}, nonsense=1)
    assert len(record) == 1


def test_navigator_series():
    with pytest.warns(UserWarning, match='nonsense') as record:
        Highstock().add_navi_series([1], nonsense=1)
    assert len(record) == 1


def test_wrong_type_in_later_plot_options(chart_class):
    chart = chart_class()
    chart.set_options('plotOptions', {'series': {'visible': True}})
    with pytest.warns(UserWarning, match='visible'):
        chart.set_options('plotOptions', {'series': {'visible': 'text'}})


def test_flag_size(page_options):
    chart = Highstock()
    chart.set_options('plotOptions', {'flags': {'width': 16, 'height': 9}})
    assert page_options(chart)['plotOptions'] == {'flags': {'width': 16, 'height': 9}}
