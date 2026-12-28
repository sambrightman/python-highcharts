# -*- coding: utf-8 -*-
"""Tests for Highchart(offline=True), which puts the scripts in the page."""
from highcharts import Highchart


def test_scripts_are_in_the_page():
    page = Highchart(offline=True).htmlcontent
    assert ' src=' not in page
    assert u'<script type="text/javascript">/* highcharts.js: \u00e9 */' in page
