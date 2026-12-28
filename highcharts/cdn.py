# -*- coding: utf-8 -*-
"""Where pages load their scripts from, and how."""
from future.standard_library import install_aliases
install_aliases()
import urllib.request

# Only the major version is fixed, so that pages, including saved ones, get bug
# and security fixes. Run the browser tests when changing it.
#
# jsDelivr serves the npm package. Unlike code.highcharts.com, it does not let
# browsers keep major version URLs for years.
DEFAULT_CDN_URL = 'https://cdn.jsdelivr.net/npm/highcharts@13'


# Files that were downloaded for offline pages, by URL. Kept until Python exits.
downloads = {}


def download(url):
    if url not in downloads:
        # Some CDNs refuse the default urllib user agent
        request = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        downloads[url] = urllib.request.urlopen(request).read().decode('utf-8')
    return downloads[url]


def header_elements(css_urls, js_urls, offline=False):
    """Return the lists of style and script elements for a page's header.

    They link to the URLs or, if offline, contain what is there now."""
    if offline:
        # "</script" would end the element, even inside a JavaScript string
        return (['<style>%s</style>' % download(url) for url in css_urls],
                ['<script type="text/javascript">%s</script>'
                 % download(url).replace('</script', '<\\/script') for url in js_urls])
    return (['<link href="%s" rel="stylesheet" />' % url for url in css_urls],
            ['<script type="text/javascript" src="%s"></script>' % url for url in js_urls])
