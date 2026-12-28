# -*- coding: utf-8 -*-
"""The frame that shows a chart in a notebook, and the sizes of charts."""
from __future__ import unicode_literals
from future.standard_library import install_aliases
install_aliases()
import html


def is_percent(size):
    return str(size).endswith('%')


def options_for_page(chart):
    """The chart's options, without a width in percent.

    Highcharts only accepts pixels there. Without a width, it fills the chart's element,
    which has the width in its style."""
    options = chart.options['chart']
    if not is_percent(options.__dict__.get('width')):
        return chart.options
    return dict(chart.options, chart={
        key: value for key, value in options.__dict__.items() if key != 'width'})


def iframe(chart):
    """Return the chart's page in an iframe element."""
    options = chart.options['chart'].__dict__
    width = options.get('width') or 820
    height = options.get('height') or 520
    if is_percent(height):  # of the width, like in Highcharts
        height = 520 if is_percent(width) else int(width) * float(height[:-1]) / 100
    # A width in percent is that of the chart's element inside the frame
    width = '"100%"' if is_percent(width) else int(width)
    return ('<iframe style="border:0;outline:none;overflow:hidden" srcdoc="%s" height=%s width=%s>'
            '</iframe>' % (html.escape(chart.htmlcontent), int(height), width))
