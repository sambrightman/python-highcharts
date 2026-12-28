"""Small data for every series type, for tests that draw or build each of them."""
from highcharts import Highchart, Highmap, Highstock
from highcharts.definitions import CALCULATED_TYPES, SERIES_TYPES

PRODUCTS = {'Highcharts': Highchart, 'Highstock': Highstock, 'Highmaps': Highmap}
DAY = 86400000

LINKS = {'data': [{'from': 'a', 'to': 'b', 'weight': 1}, {'from': 'b', 'to': 'c', 'weight': 2}]}
TREE = {'data': [{'id': 'a', 'name': 'a'}, {'id': 'b', 'parent': 'a', 'name': 'b', 'value': 1},
                 {'id': 'c', 'parent': 'a', 'name': 'c', 'value': 2}]}
SHAPE = {'type': 'Polygon', 'coordinates': [[[0, 0], [0, 9], [9, 9], [9, 0], [0, 0]]]}
GEOJSON = {'type': 'FeatureCollection', 'features': [
    {'type': 'Feature', 'id': 'a', 'properties': {'name': 'a'}, 'geometry': SHAPE}]}
PRICES = [[day * DAY, 10 + day % 5, 13 + day % 3, 8 - day % 2, 11 + day % 4] for day in range(80)]
NUMBERS = {'data': [[0, 1], [1, 3], [2, 2]]}
RANGES = {'data': [[0, 1, 3], [1, 2, 5], [2, 1, 4]]}

SERIES = {
    'arcdiagram': LINKS, 'dependencywheel': LINKS, 'networkgraph': LINKS, 'sankey': LINKS,
    'organization': LINKS,
    'arearange': RANGES, 'areasplinerange': RANGES, 'columnrange': RANGES, 'dumbbell': RANGES,
    'errorbar': RANGES, 'bubble': RANGES, 'contour': RANGES, 'heatmap': RANGES,
    'tilemap': RANGES, 'scatter3d': RANGES, 'variwide': RANGES,
    'boxplot': {'data': [[0, 1, 2, 3, 4, 5], [1, 1, 2, 3, 4, 5]]},
    'bullet': {'data': [{'y': 5, 'target': 7}]},
    'gauge': {'data': [5]}, 'solidgauge': {'data': [5]},
    'item': {'data': [['a', 3], ['b', 5]]},
    'packedbubble': {'data': [{'name': 'a', 'value': 3}, {'name': 'b', 'value': 5}]},
    'pictorial': {'data': [5], 'paths': [{'definition': 'M 0 0 L 9 9 L 9 0 Z'}]},
    'renko': {'data': [[day * DAY, day * 5] for day in range(20)]},
    'sunburst': TREE, 'treegraph': TREE, 'treemap': TREE,
    'timeline': {'data': [{'x': 0, 'name': 'a', 'label': 'a'}, {'x': DAY, 'name': 'b', 'label': 'b'}]},
    'variablepie': {'data': [{'name': 'a', 'y': 1, 'z': 2}, {'name': 'b', 'y': 2, 'z': 1}]},
    'vector': {'data': [[0, 0, 1, 90], [1, 1, 2, 45]]},
    'venn': {'data': [{'sets': ['a'], 'value': 2}, {'sets': ['b'], 'value': 2},
                      {'sets': ['a', 'b'], 'value': 1}]},
    'windbarb': {'data': [[0, 9, 90], [DAY, 20, 45]]},
    'wordcloud': {'data': [['a', 1], ['b', 2]]},
    'xrange': {'data': [{'x': 0, 'x2': DAY, 'y': 0}]},
    'flags': {'data': [{'x': DAY, 'title': 'a'}]},
    'flowmap': {'data': [{'from': [1, 1], 'to': [8, 8], 'weight': 1}]},
    'geoheatmap': {'data': [[1, 1, 5], [2, 2, 6]]},
    'map': {'data': [{'id': 'a', 'value': 1}], 'mapData': GEOJSON, 'joinBy': 'id'},
    'mapbubble': {'data': [{'id': 'a', 'z': 1}], 'mapData': GEOJSON, 'joinBy': 'id'},
    'mapline': {'data': [{'geometry': {'type': 'LineString', 'coordinates': [[1, 1], [8, 8]]}}]},
    'mappoint': {'data': [{'lon': 5, 'lat': 5}]},
    'tiledwebmap': {'data': [], 'provider': {'type': 'OpenStreetMap', 'theme': 'Standard'}},
}
PRICE_TYPES = ['candlestick', 'heikinashi', 'hlc', 'hollowcandlestick', 'ohlc',
               'pointandfigure']

ALL_TYPES = [(PRODUCTS[product], kind) for kind, series_type in sorted(SERIES_TYPES.items())
             for product in series_type[0].split()]


def type_name(value):
    return value if isinstance(value, str) else value.__name__


def chart_with(cls, kind):
    """Return a chart whose series named "tested" has this type."""
    chart = cls()
    if '3d' in kind:
        chart.set_options('chart', {'options3d': {'enabled': True, 'alpha': 10}})
    if cls is Highmap and kind not in ('heatmap', 'map', 'pie', 'tilemap', 'contour', 'variablepie'):
        chart.add_data_set([], 'map', 'background', mapData=GEOJSON)
    if kind in CALCULATED_TYPES:
        if cls is Highstock:
            chart.add_data_set(PRICES, 'ohlc', 'prices', id='prices')
            chart.add_data_set([[row[0], 100] for row in PRICES], 'column', 'volume', id='volume')
            options = {'linkedTo': 'prices'}
            if SERIES_TYPES[kind][1][-1].rsplit('/')[-1] in VOLUME_SCRIPTS:
                options['params'] = {'volumeSeriesID': 'volume'}
        else:
            chart.add_data_set([3, 5, 2, 8, 6, 5], 'column', 'numbers', id='numbers')
            options = {'baseSeries': 'numbers'}
        chart.add_data_set([], kind, 'tested', **options)
    else:
        options = dict(SERIES.get(kind, NUMBERS))
        if kind in PRICE_TYPES:
            options = {'data': PRICES}
        chart.add_data_set(options.pop('data'), kind, 'tested', **options)
    return chart


VOLUME_SCRIPTS = ['accumulation-distribution.js', 'chaikin.js', 'cmf.js', 'klinger.js', 'mfi.js',
                  'obv.js', 'volume-by-price.js', 'vwap.js']
