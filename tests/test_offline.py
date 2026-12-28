# -*- coding: utf-8 -*-
"""Tests for offline=True, which puts the scripts in the page."""
import io

from highcharts.cdn import header_elements
from local_data import LocalHandler


def test_scripts_are_in_the_page(chart_class):
    page = chart_class(offline=True).htmlcontent
    assert ' src=' not in page
    assert u'<script type="text/javascript">/* jquery.min.js: \u00e9 */' in page
    assert u'<script type="text/javascript">/* boost.js: \u00e9 */' in page


def test_scripts_are_linked_by_default(chart_class):
    page = chart_class().htmlcontent
    assert '/jquery.min.js"></script>' in page
    assert '/* ' not in page.split('</head>')[0]


def test_stylesheets_are_in_the_page(chart_class):
    chart = chart_class(offline=True)
    chart.add_CSSsource('https://example.com/npm/highcharts@13/css/highcharts.css')
    assert u'<style>/* highcharts.css: \u00e9 */</style>' in chart.htmlcontent


def test_scripts_cannot_end_their_element():
    css, js = header_elements([], ['https://example.com/jquery/end-tag.js'], offline=True)
    assert js[0].count('</script') == 1


def test_saved_page_is_utf8(chart_class, tmpdir):
    chart = chart_class(offline=True)
    chart.save_file(str(tmpdir.join('chart')))
    with io.open(str(tmpdir.join('chart.html')), encoding='utf-8') as f:
        assert u'\u00e9' in f.read()


def test_scripts_are_downloaded_once(chart_class, monkeypatch):
    requests = []
    http_open = LocalHandler.http_open

    def record(self, request):
        requests.append(request.get_full_url())
        return http_open(self, request)

    monkeypatch.setattr(LocalHandler, 'https_open', record)
    pages = [chart_class(offline=True).htmlcontent for _ in range(2)]
    assert '/* boost.js' in pages[1]
    assert sorted(requests) == sorted(chart_class().JSsource)
