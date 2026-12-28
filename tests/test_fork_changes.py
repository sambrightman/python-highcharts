"""Offline tests for changes merged on the sambrightman fork."""
import datetime
import json
import unittest

from highcharts import Highchart, Highmap, Highstock
from highcharts.highcharts import highchart_types
from highcharts.highmaps import highmap_types
from highcharts.highstock import highstock_types

CHARTS = (Highchart, Highmap, Highstock)
TYPES = (highchart_types, highmap_types, highstock_types)


def option_json(chart):
    chart.buildcontent()
    return json.loads(chart.option)


class TestChartOptions(unittest.TestCase):

    def check(self, chart_class, section, options):
        chart = chart_class()
        chart.set_options(section, options)
        built = option_json(chart)[section]
        for key, value in options.items():
            self.assertEqual(built[key], value, (chart_class.__name__, key))

    def test_boost(self):
        for cls in CHARTS:
            self.check(cls, 'boost', {
                'enabled': True, 'allowForce': False, 'seriesThreshold': 5,
                'useGPUTranslations': True, 'usePreallocated': True})

    def test_panning(self):
        for cls in CHARTS:
            self.check(cls, 'chart', {'panning': True, 'panKey': 'shift'})
            self.check(cls, 'chart', {'panning': {'enabled': True, 'type': 'xy'}})

    def test_floating_range_selector(self):
        self.check(Highstock, 'rangeSelector', {'floating': True, 'x': 3, 'y': -4})

    def test_split_tooltip(self):
        self.check(Highstock, 'tooltip', {'split': True})

    def test_download_svg_label(self):
        for cls in CHARTS:
            chart = cls()
            chart.set_options('lang', {'downloadSVG': 'Save'})
            chart.buildcontent()
            self.assertEqual(json.loads(chart.setoption)['lang']['downloadSVG'], 'Save')

    def test_plot_line_dash_style(self):
        chart = Highstock()
        chart.set_options('yAxis', {'plotLines': [{'value': 1, 'dashStyle': 'dash'}]})
        self.assertEqual(option_json(chart)['yAxis']['plotLines'][0]['dashStyle'], 'dash')

    def test_plot_line_datetime(self):
        chart = Highchart()
        chart.set_options('xAxis', {'plotLines': [{'value': datetime.datetime(2020, 7, 21)}]})
        chart.buildcontent()
        self.assertIn('Date.UTC(2020,6,21', chart.option)


class TestSources(unittest.TestCase):

    def test_boost_loaded_last(self):
        for cls in CHARTS:
            self.assertTrue(cls().JSsource[-1].endswith('/modules/boost.js'), cls.__name__)

    def test_wordcloud_loaded(self):
        self.assertTrue(any('wordcloud' in src for src in Highchart().JSsource))

    def test_add_single_source(self):
        for cls in CHARTS:
            chart = cls()
            chart.add_JSsource('https://example.com/x.js')
            self.assertEqual(chart.JSsource[-1], 'https://example.com/x.js')


class TestSeries(unittest.TestCase):

    def series(self, chart, series_type, data, **kwargs):
        chart.add_data_set(data, series_type, name='S', **kwargs)
        chart.buildcontent()
        return json.loads(chart.data)[0]

    def test_boost_series_options(self):
        for cls, kind in ((Highchart, 'line'), (Highmap, 'heatmap'), (Highstock, 'line')):
            built = self.series(cls(), kind, [[0, 1]], boostThreshold=10, boostBlending='add')
            self.assertEqual((built['boostThreshold'], built['boostBlending']), (10, 'add'))

    def test_negative_colors(self):
        built = self.series(Highchart(), 'areasplinerange', [[0, 1, 2]],
                            negativeColor='red', negativeFillColor='blue')
        self.assertEqual((built['negativeColor'], built['negativeFillColor']), ('red', 'blue'))
        self.assertEqual(self.series(Highstock(), 'candlestick', [[0, 1, 2, 0, 1]],
                                     negativeColor='red')['negativeColor'], 'red')

    def test_wordcloud(self):
        built = self.series(Highchart(), 'wordcloud', [{'name': 'python', 'weight': 3}])
        self.assertEqual(built['type'], 'wordcloud')
        self.assertEqual(built['data'][0]['weight'], 3)

    def test_sma(self):
        built = self.series(Highstock(), 'sma', [], linkedTo='main', params={'period': 5})
        self.assertEqual((built['linkedTo'], built['params']), ('main', {'period': 5}))

    def test_flags_allow_overlap(self):
        built = self.series(Highstock(), 'flags', [{'x': 1, 'title': 'A'}], allowOverlapX=True)
        self.assertIs(built['allowOverlapX'], True)

    def test_mismatch_reports_expected_types(self):
        # Several allowed types are held in a tuple, which used to break "%".
        for types in TYPES:
            kind = 'heatmap' if types is highmap_types else 'line'
            with self.assertRaises(types.OptionTypeError) as caught:
                types.SeriesOptions(kind, color=5)
            self.assertIn('Expected', str(caught.exception))

    def test_suppress_errors_is_not_written_to_the_page(self):
        for cls, kind in ((Highchart, 'line'), (Highmap, 'heatmap'), (Highstock, 'line')):
            self.assertNotIn('suppress_errors', self.series(cls(), kind, [[0, 1]]))

    def test_suppress_errors(self):
        for types in TYPES:
            kind = 'heatmap' if types is highmap_types else 'line'
            types.SeriesOptions(kind, suppress_errors=True, color=5)


if __name__ == '__main__':
    unittest.main()
