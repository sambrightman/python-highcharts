"""Local copies of the data the examples load, served in place of the network."""
import io
import json
import re

from future.standard_library import install_aliases
install_aliases()
import urllib.request
from urllib.error import HTTPError
from urllib.parse import parse_qs, urlparse
from urllib.response import addinfourl

TIMES = [1500000000000 + day * 86400000 for day in range(60)]
MINUTES = [1500000000000 + minute * 60000 for minute in range(60)]


def feature(kind, coordinates, **properties):
    return {'type': 'Feature', 'properties': properties,
            'geometry': {'type': kind, 'coordinates': coordinates}}


def map_script(name):
    """Mimic the files in Highcharts' map collection."""
    square = [[0, 0], [0, 10], [10, 10], [0, 0]]
    features = [
        feature('Polygon', [square], **{'name': 'Alabama', 'hc-key': 'us-al'}),
        feature('MultiPolygon', [[square]], **{'name': 'Alaska', 'hc-key': 'us-ak'}),
    ] + [feature('MultiLineString', [square], **{'hc-group': '__lines__'})] * 4
    data = {'type': 'FeatureCollection', 'title': 'a = b', 'features': features}
    return 'Highcharts.maps["%s"] = %s;\n' % (name, json.dumps(data))


AUSTRALIA = {'type': 'FeatureCollection', 'features': [
    feature('Polygon', [[[0, 0], [0, 1], [1, 1]]], name='South Australia', code_hasc='AU.SA'),
    feature('LineString', [[0, 0], [1, 1]], name='Murray'),
    feature('Point', [1, 2], name='Canberra'),
]}

# Checked in order against the end of the URL's file name.
DATA = [
    ('.geo.json', AUSTRALIA),
    ('us-capitals.json', [{'abbrev': 'AL', 'parentState': 'Alabama', 'capital': 'Montgomery',
                           'lat': 32.38, 'lon': -86.3, 'population': 205764}]),
    ('us-counties-unemployment.json', [{'code': 'us-al-001', 'name': 'Autauga', 'value': 6.3}]),
    ('us-population-density.json', [{'code': 'al', 'value': 94.65}]),
    ('large-dataset.json', {'pointStart': TIMES[0], 'pointInterval': 3600000, 'data': [1, 2, 3]}),
    ('range.json', [[t, 1.5, 9.5] for t in TIMES]),
    # lazy-loading.py adds a point in 2011 to the end of this
    ('aapl-historical.json', [[t - 10 ** 12, 10, 12, 9, 11] for t in TIMES]),
    ('new-intraday.json', [[t, 1.5] for t in MINUTES]),
    ('ohlcv.json', [[t, 10, 12, 9, 11, 5000] for t in TIMES]),
    ('ohlc.json', [[t, 10, 12, 9, 11] for t in TIMES]),
    ('.json', [[t, 1.5] for t in TIMES]),
]


def body_for(url):
    map_name = re.search(r'/(?:mapdata|map-collection@\d+)/([^?]+)\.js(?:\?|$)', url)
    if map_name:
        return map_script(map_name.group(1))
    if url.endswith('/end-tag.js'):
        return 'var tag = "</script>";'
    if '/npm/highcharts@' in url or 'jquery' in url:
        return u'/* %s: \u00e9 */' % url.split('/')[-1]
    query = parse_qs(urlparse(url).query)
    path = query.get('filename', [urlparse(url).path])[0]
    for ending, data in DATA:
        if path.endswith(ending):
            text = json.dumps(data)
            return '/* comment */\ncallback(%s);' % text if 'callback' in query else text
    raise AssertionError('No local data for %s' % url)


class LocalHandler(urllib.request.BaseHandler):
    handler_order = 1  # ahead of the real HTTP handlers

    def http_open(self, request):
        url = request.get_full_url()
        if 'urllib' in (request.get_header('User-agent') or 'urllib'):
            # code.highcharts.com does this to clients that look like scripts
            raise HTTPError(url, 403, 'Forbidden', {}, io.BytesIO())
        response = addinfourl(io.BytesIO(body_for(url).encode('utf-8')), {}, url, 200)
        response.msg = 'OK'
        return response

    https_open = http_open
