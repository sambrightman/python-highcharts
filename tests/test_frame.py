"""Charts in notebooks, which show them in a frame, and the sizes of charts."""
import re

import pytest
from future.standard_library import install_aliases
install_aliases()
import html


def size(chart):
    """The size of a chart's frame, as the HTML attributes."""
    return re.search(r' height=(\S+) width=([^\s>]+)></iframe>$', chart.iframe).groups()


@pytest.mark.parametrize('options', [
    {}, {'options3d': {'enabled': True}}], ids=['flat', '3d'])
def test_frame_contains_the_page(chart_class, options):
    """Lines and spaces are kept, since JavaScript comments and texts need them."""
    chart = chart_class()
    chart.set_options('chart', options)
    chart.set_options('title', {'text': 'two  spaces #1 50%'})
    chart.add_JSscript('// a comment\nwindow.a = 1', 'end')
    page = re.search(r' srcdoc="([^"]*)"', chart.iframe).group(1)
    assert page == html.escape(chart.htmlcontent)


@pytest.mark.parametrize('options, expected', [
    ({}, ('520', '820')),
    ({'width': 700, 'height': 300}, ('300', '700')),
    ({'width': '700', 'height': '300'}, ('300', '700')),
    ({'width': '100%', 'height': 300}, ('300', '"100%"')),
    ({'width': '50%'}, ('520', '"100%"')),  # the chart fills half of the frame
    ({'width': 700, 'height': '50%'}, ('350', '700')),  # half of the width
    ({'width': '100%', 'height': '50%'}, ('520', '"100%"')),
], ids=str)
def test_frame_size(chart_class, options, expected):
    chart = chart_class()
    chart.set_options('chart', options)
    assert size(chart) == expected


def test_width_in_percent(chart_class, page_options):
    """Highcharts only knows widths in pixels, but fills the element that it is in."""
    chart = chart_class()
    chart.set_options('chart', {'width': '50%', 'height': 300})
    assert 'width' not in page_options(chart)['chart']
    assert page_options(chart)['chart']['height'] == 300
    assert 'style="width:50%;height:300px;"' in chart.htmlcontent
    assert chart.options['chart'].width == '50%'
