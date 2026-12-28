"""Run the generated JavaScript for JSONP charts against a stub browser.

Needs node on the PATH; no network access and no real Highcharts.
"""
import json
import re
import subprocess
import unittest

from highcharts import Highchart, Highmap, Highstock
from highcharts.highstock.highstock import OptionTypeError

try:
    subprocess.check_output(['node', '--version'])
    HAVE_NODE = True
except (OSError, subprocess.CalledProcessError):
    HAVE_NODE = False

# Series passed to addSeries count as drawn once a redraw follows them.
STUB = r"""
var pending = [], drawn = [], callbacks = [], navigator_ = null;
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
$.getJSON = function (url, cb) { callbacks.push([url, cb]); };
var document = {};
"""
FINISH = r"""
// Responses may start further requests
while (callbacks.length) { var c = callbacks.shift(); c[1]([[0, c[0]]]); }
console.log(JSON.stringify({drawn: drawn, pending: pending, navigator: navigator_}));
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


@unittest.skipUnless(HAVE_NODE, 'needs node')
class TestJsonp(unittest.TestCase):

    CHARTS = (Highchart, Highmap, Highstock)

    def test_each_series_gets_its_own_data(self):
        for cls in self.CHARTS:
            chart = cls()
            chart.add_data_from_jsonp('a', name='A')
            chart.add_data_from_jsonp('b', name='B')
            self.assertEqual(loaded(run(chart)), {'A': [[0, 'a']], 'B': [[0, 'b']]})

    def test_series_options_are_kept(self):
        for cls, kind in ((Highchart, 'area'), (Highmap, 'heatmap'), (Highstock, 'candlestick')):
            chart = cls()
            chart.add_data_from_jsonp('a', series_type=kind, name='A', visible=False)
            result = run(chart)
            series = (result['drawn'] + result['pending'])[0]
            self.assertEqual((series['type'], series['visible']), (kind, False))

    def test_positional_data_name_still_accepted(self):
        """The released signature is (data_src, data_name, series_type, name)."""
        for cls, kind in ((Highchart, 'line'), (Highmap, 'map'), (Highstock, 'line')):
            chart = cls()
            chart.add_data_from_jsonp('a', 'json_data', kind, 'A')
            self.assertEqual(loaded(run(chart)), {'A': [[0, 'a']]})

    def test_different_data_names(self):
        for cls in self.CHARTS:
            chart = cls()
            chart.add_data_from_jsonp('a', data_name='first', name='A')
            chart.add_data_from_jsonp('b', data_name='second', name='B')
            self.assertEqual(loaded(run(chart)), {'A': [[0, 'a']], 'B': [[0, 'b']]})

    def test_series_are_drawn_after_loading(self):
        for cls in self.CHARTS:
            chart = cls()
            chart.add_data_from_jsonp('a', name='A')
            result = run(chart)
            self.assertEqual([s['name'] for s in result['drawn']], ['A'], cls.__name__)

    def test_inline_and_jsonp_series_together(self):
        for cls in self.CHARTS:
            for inline_first in (True, False):
                chart = cls()
                if inline_first:
                    chart.add_data_set([[0, 1]], name='inline')
                chart.add_data_from_jsonp('a', name='remote')
                if not inline_first:
                    chart.add_data_set([[0, 1]], name='inline')
                result = run(chart)
                self.assertEqual(loaded(result), {'inline': [[0, 1]], 'remote': [[0, 'a']]})
                self.assertEqual(result['pending'], [])

    def test_map_scripts_can_use_the_data(self):
        """Highmap scripts run after loading, so they can change the data by name."""
        chart = Highmap()
        chart.add_data_from_jsonp('a', data_name='first', name='A')
        chart.add_data_from_jsonp('b', data_name='second', name='B')
        chart.add_JSscript('first.push(1); second.push(2);', 'head')
        self.assertEqual(loaded(run(chart)), {'A': [[0, 'a'], 1], 'B': [[0, 'b'], 2]})

    def test_map_and_data_from_jsonp(self):
        chart = Highmap()
        chart.add_data_from_jsonp('a', name='A')
        chart.add_data_from_jsonp('b', name='B')
        chart.set_map_source('m', jsonp_map=True)
        result = run(chart)
        self.assertEqual(loaded(result), {'A': [[0, 'a']], 'B': [[0, 'b']]})
        self.assertEqual(result['drawn'][0]['mapData'], [[0, 'm']])

    def test_navigator_uses_first_source(self):
        chart = Highstock()
        chart.add_navi_series_from_jsonp()
        chart.add_data_from_jsonp('a', name='A')
        chart.add_data_from_jsonp('b', name='B')
        result = run(chart)
        self.assertEqual(result['navigator']['data'], [[0, 'a']])
        self.assertEqual(loaded(result), {'A': [[0, 'a']], 'B': [[0, 'b']]})

    def test_navigator_with_its_own_source(self):
        chart = Highstock()
        chart.add_data_from_jsonp('a', name='A')
        chart.add_navi_series_from_jsonp('n')
        chart.add_JSscript('chart.redraw();', 'end')
        result = run(chart)
        self.assertEqual(result['navigator']['data'], [[0, 'n']])
        self.assertEqual(loaded(result), {'A': [[0, 'a']]})

    def test_navigator_without_a_source(self):
        chart = Highstock()
        chart.add_navi_series_from_jsonp()
        with self.assertRaises(OptionTypeError):
            chart.buildcontent()


if __name__ == '__main__':
    unittest.main()
