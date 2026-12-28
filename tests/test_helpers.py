"""Tests for the data loading helpers."""
import datetime
import json
import unittest

from highcharts import Highmap
from highcharts.highmaps import highmap_helper
from highcharts.highstock import highstock_helper

HELPERS = (highmap_helper, highstock_helper)


class TestLoaders(unittest.TestCase):

    def test_json_loader(self):
        for helper in HELPERS:
            data = helper.json_loader('https://www.highcharts.com/samples/data/aapl-c.json')
            self.assertEqual(data[0], [1500000000000, 1.5])

    def test_jsonp_loader(self):
        url = 'https://www.highcharts.com/samples/data/jsonp.php?filename=aapl-c.json&callback=?'
        for helper in HELPERS:
            data = helper.jsonp_loader(url, sub_d=r'(\/\*.*\*\/\n)')
            self.assertEqual(data[0], [1500000000000, 1.5])

    def test_js_map_loader(self):
        """Map files end with a semicolon, and may contain ' = ' in the data."""
        data = highmap_helper.js_map_loader('https://code.highcharts.com/mapdata/custom/europe.js')
        self.assertEqual(data['title'], 'a = b')
        self.assertEqual(data['features'][0]['properties']['hc-key'], 'us-al')

    def test_map_source_name(self):
        chart = Highmap()
        chart.set_map_source('https://code.highcharts.com/mapdata/custom/europe.js')
        self.assertIn('Highcharts.geojson(Highcharts.maps["custom/europe"])', chart.jsmap)


class TestDateDecoding(unittest.TestCase):

    def decode(self, text):
        return [json.loads(json.dumps([text]), cls=helper.JSONPDecoder)[0] for helper in HELPERS]

    def test_date(self):
        """JavaScript months count from zero."""
        for value in self.decode('Date.UTC(2020,6,21)'):
            self.assertEqual(value, datetime.datetime(2020, 7, 21))

    def test_time(self):
        for value in self.decode('Date.UTC(2020,6,21,15,40,4)'):
            self.assertEqual(value.replace(tzinfo=None), datetime.datetime(2020, 7, 21, 15, 40, 4))

    def test_milliseconds(self):
        for value in self.decode('Date.UTC(2020,6,21,15,40,4,250)'):
            self.assertEqual(value.microsecond, 250000)


if __name__ == '__main__':
    unittest.main()
