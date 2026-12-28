# -*- coding: utf-8 -*-
"""Where pages load the Highcharts scripts from."""

# Only the major version is fixed, so that pages, including saved ones, get bug
# and security fixes. Run the browser tests when changing it.
#
# jsDelivr serves the npm package. Unlike code.highcharts.com, it does not let
# browsers keep major version URLs for years.
DEFAULT_CDN_URL = 'https://cdn.jsdelivr.net/npm/highcharts@13'
