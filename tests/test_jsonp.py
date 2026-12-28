"""Run the generated JavaScript for JSONP charts against a stub browser.

Needs node on the PATH; no network access and no real Highcharts.
"""
import json
import os
import re
import subprocess

import pytest

from highcharts import Highchart, Highmap, Highstock
from highcharts.highstock.highstock import OptionTypeError

try:
    subprocess.check_output(['node', '--version'])
    HAVE_NODE = True
except (OSError, subprocess.CalledProcessError):
    HAVE_NODE = False

# Series passed to addSeries count as drawn once a redraw follows them.
STUB = r"""
var pending = [], drawn = [], callbacks = [], requests = [], navigator_ = null;
var chart = {
  addSeries: function (s, redraw) { pending.push(s); if (redraw !== false) chart.redraw(); },
  redraw: function () { drawn = drawn.concat(pending); pending = []; }
};
function Chart(option) {
  navigator_ = (option.navigator || {}).series || null;
  if (Array.isArray(option.series)) { drawn = drawn.concat(option.series); }
  return chart;
}
var Highcharts = {setOptions: function () {}, StockChart: Chart, Chart: Chart, Map: Chart};
function $(f) { if (typeof f === 'function') { f(); } return {ready: function (g) { g(); }}; }
$.getJSON = function (url, cb) { requests.push(url); callbacks.push([url, cb]); };
var document = {};
"""
FINISH = r"""
// Responses may start further requests
while (callbacks.length) { var c = callbacks.shift(); c[1]([[0, c[0]]]); }
console.log(JSON.stringify({drawn: drawn, pending: pending, requests: requests, navigator: navigator_}));
"""


def run(chart):
    chart.buildcontent()
    scripts = re.findall(r'<script[^>]*>(.*?)</script>',
                         chart._htmlcontent.decode('utf-8'), re.S)
    source = STUB + max(scripts, key=len) + FINISH
    process = subprocess.Popen(['node', '-'], stdin=subprocess.PIPE,
                               stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    out, err = process.communicate(source.encode('utf-8'))
    if process.returncode:
        raise AssertionError(err.decode('utf-8'))
    return json.loads(out.decode('utf-8'))


def loaded(result):
    """Map series name to data, whether or not it was drawn."""
    return {s['name']: s['data'] for s in result['drawn'] + result['pending']}


# Fail in CI, where a skip would go unnoticed. Its Python 2.7 container has no node, and
# does not set CI.
pytestmark = pytest.mark.skipif(not HAVE_NODE and 'CI' not in os.environ, reason='needs node')


@pytest.fixture
def chart(chart_class):
    return chart_class()


@pytest.fixture
def stock():
    return Highstock()


def test_each_series_gets_its_own_data(chart):
    chart.add_data_from_jsonp('a', name='A')
    chart.add_data_from_jsonp('b', name='B')
    assert loaded(run(chart)) == {'A': [[0, 'a']], 'B': [[0, 'b']]}


def test_different_data_names(chart):
    chart.add_data_from_jsonp('a', data_name='first', name='A')
    chart.add_data_from_jsonp('b', data_name='second', name='B')
    assert loaded(run(chart)) == {'A': [[0, 'a']], 'B': [[0, 'b']]}


@pytest.mark.parametrize('cls, kind', [
    (Highchart, 'area'), (Highmap, 'heatmap'), (Highstock, 'candlestick')])
def test_series_options_are_kept(cls, kind):
    chart = cls()
    chart.add_data_from_jsonp('a', series_type=kind, name='A', visible=False)
    series, = run(chart)['drawn']
    assert (series['type'], series['visible']) == (kind, False)


@pytest.mark.parametrize('cls, kind', [
    (Highchart, 'line'), (Highmap, 'map'), (Highstock, 'line')])
def test_positional_arguments(cls, kind):
    chart = cls()
    chart.add_data_from_jsonp('a', 'json_data', kind, 'A')
    assert loaded(run(chart)) == {'A': [[0, 'a']]}


@pytest.mark.parametrize('inline_first', [True, False])
def test_inline_and_jsonp_series_together(chart, inline_first):
    if inline_first:
        chart.add_data_set([[0, 1]], name='inline')
    chart.add_data_from_jsonp('a', name='remote')
    if not inline_first:
        chart.add_data_set([[0, 1]], name='inline')
    result = run(chart)
    assert loaded(result) == {'inline': [[0, 1]], 'remote': [[0, 'a']]}
    assert result['pending'] == []


def test_series_are_drawn_after_loading(chart):
    chart.add_data_from_jsonp('a', name='A')
    assert [series['name'] for series in run(chart)['drawn']] == ['A']


def test_map_scripts_can_use_the_data():
    """Highmap scripts run after loading, so they can change the data by name."""
    chart = Highmap()
    chart.add_data_from_jsonp('a', data_name='first', name='A')
    chart.add_data_from_jsonp('b', data_name='second', name='B')
    chart.add_JSscript('first.push(1); second.push(2);', 'head')
    assert loaded(run(chart)) == {'A': [[0, 'a'], 1], 'B': [[0, 'b'], 2]}


def test_map_and_data_from_jsonp():
    chart = Highmap()
    chart.add_data_from_jsonp('a', name='A')
    chart.add_data_from_jsonp('b', name='B')
    chart.set_map_source('m', jsonp_map=True)
    result = run(chart)
    assert loaded(result) == {'A': [[0, 'a']], 'B': [[0, 'b']]}
    assert result['drawn'][0]['mapData'] == [[0, 'm']]


def test_navigator_uses_first_source(stock):
    stock.add_navi_series_from_jsonp()
    stock.add_data_from_jsonp('a', name='A')
    stock.add_data_from_jsonp('b', name='B')
    result = run(stock)
    assert result['navigator']['data'] == [[0, 'a']]
    assert loaded(result) == {'A': [[0, 'a']], 'B': [[0, 'b']]}


def test_scripts_can_use_the_navigator_data(stock):
    """The main series shares the navigator's data, and loads it only once."""
    stock.add_data_from_jsonp('a', name='A')
    stock.add_navi_series_from_jsonp()
    stock.add_JSscript('json_data.push([1, null]);', 'head')
    result = run(stock)
    assert result['requests'] == ['a']
    assert result['navigator']['data'] == [[0, 'a'], [1, None]]
    assert loaded(result) == {'A': [[0, 'a'], [1, None]]}


def test_navigator_with_its_own_source(stock):
    stock.add_data_from_jsonp('a', name='A')
    stock.add_navi_series_from_jsonp('n')
    stock.add_JSscript('chart.redraw();', 'end')
    result = run(stock)
    assert result['navigator']['data'] == [[0, 'n']]
    assert loaded(result) == {'A': [[0, 'a']]}


def test_navigator_without_a_source(stock):
    stock.add_navi_series_from_jsonp()
    with pytest.raises(OptionTypeError):
        stock.buildcontent()
