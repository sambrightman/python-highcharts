# -*- coding: utf-8 -*-
"""Options that are written to the page without checking them."""
from past.builtins import basestring

import os
import re
import sys
import warnings

JS_FUNCTION = re.compile(r'\s*(async\s+)?function\b[^(]*\([^)]*\)\s*\{')

# Groups of options that every chart passes to Highcharts as they are
FREE_GROUPS = ['accessibility', 'annotations', 'caption', 'data', 'dataTable', 'defs',
               'palette', 'responsive', 'sonification', 'time']

# The scripts that groups need. Others are part of the scripts that are always loaded.
GROUP_SCRIPTS = {
    'annotations': ['/modules/annotations.js'],
    'colorAxis': ['/modules/coloraxis.js'],
    'data': ['/modules/data.js'],
    'navigation.bindings': ['/modules/annotations-advanced.js'],
    'navigation.events': ['/modules/annotations-advanced.js'],
    'sonification': ['/modules/sonification.js'],
    'stockTools': [
        '/indicators/indicators-all.js', '/modules/drag-panes.js',
        '/modules/annotations-advanced.js', '/modules/price-indicator.js',
        '/modules/full-screen.js', '/modules/stock-tools.js'],
}
GROUP_STYLES = {
    'stockTools': ['/css/stocktools/gui.css', '/css/annotations/popup.css'],
}


def to_js(value, script_class):
    """Copy a value, with script_class around the strings that are JavaScript functions."""
    if isinstance(value, dict):
        return {k: to_js(v, script_class) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [to_js(v, script_class) for v in value]
    if isinstance(value, basestring) and JS_FUNCTION.match(value):
        return script_class(value)
    return value


def plain(value, script_class):
    """Like to_js, for a value without a class. Text by itself stays text."""
    return to_js(value, script_class) if isinstance(value, (dict, list)) else value


def merge(old, new):
    for key, value in new.items():
        if isinstance(value, dict) and isinstance(old.get(key), dict):
            merge(old[key], value)
        else:
            old[key] = value


def add_group_files(chart, name):
    """Load the scripts and styles that a group of options needs."""
    chart.add_JSsource([chart.cdn_url + url for url in GROUP_SCRIPTS.get(name, [])])
    chart.add_CSSsource([chart.cdn_url + url for url in GROUP_STYLES.get(name, [])
                         if chart.cdn_url + url not in chart.CSSsource])


def clear_group(chart, name):
    """Write null for a group of options, such as a title to hide."""
    if name in chart.setOptions or name == 'chart':
        return  # these hold what the page needs, and null would mean nothing
    if chart.options.get(name) is not None:
        chart.cleared[name] = type(chart.options[name])
    chart.options[name] = None


def restore_group(chart, name):
    """Allow options in a group that was cleared."""
    if name in chart.cleared:
        chart.options[name] = chart.cleared.pop(name)()


def set_group(chart, name, value, script_class):
    """Set a group of options, or add to it if both are dicts."""
    add_group_files(chart, name)
    value = to_js(value, script_class)
    if isinstance(value, dict) and isinstance(chart.options.get(name), dict):
        merge(chart.options[name], value)
    else:
        chart.options[name] = value


def add_type_options(chart, name, options, options_class, table):
    """Set plotOptions for a type from add_series_type, or add to them."""
    base, types = chart.series_types[name], chart.options['plotOptions'].__dict__
    warn_unknown(name, options, table['common'], table[base])
    if name in types:
        types[name].update(base, **options)
    else:
        types[name] = options_class(series_type=base, **options)


def warn(message):
    """Warn about the line that called this package."""
    package = os.path.join(os.path.dirname(os.path.abspath(__file__)), '')
    level, frame = 1, sys._getframe()
    while frame.f_back and os.path.abspath(frame.f_code.co_filename).startswith(package):
        level, frame = level + 1, frame.f_back
    warnings.warn(message, stacklevel=level)


def warn_unknown(series_type, options, *allowed):
    """Warn about options of a series that are not written to the page."""
    if options.get('suppress_errors'):
        return
    unknown = [name for name in options
               if name != 'suppress_errors' and not any(name in names for names in allowed)]
    if unknown:
        warn('Options not supported for %s series, and ignored: %s'
             % (series_type, ', '.join(sorted(unknown))))
