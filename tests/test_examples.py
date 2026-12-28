"""Run every example, and check that it produces a page."""
import glob
import os

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXAMPLES = sorted(glob.glob(os.path.join(ROOT, 'examples', '*', '*.py')))
NOTEBOOKS = sorted(glob.glob(os.path.join(ROOT, 'examples', 'ipynb', '*', '*.ipynb')))


def example_name(path):
    return os.path.relpath(path, os.path.join(ROOT, 'examples'))


@pytest.mark.filterwarnings('error:Option')
@pytest.mark.parametrize('path', EXAMPLES, ids=example_name)
def test_example(run_example, path):
    chart = run_example(path)
    assert chart.data_temp
    assert '<div id="%s"' % chart.div_name in chart.htmlcontent


@pytest.mark.filterwarnings('error:Option')
@pytest.mark.parametrize('path', NOTEBOOKS, ids=example_name)
def test_notebook(run_notebook, path):
    chart = run_notebook(path)
    assert chart.data_temp
    assert chart.iframe.startswith('<iframe ')


@pytest.mark.parametrize('paths', [EXAMPLES, NOTEBOOKS], ids=['scripts', 'notebooks'])
def test_examples_are_found(paths):
    assert {os.path.basename(os.path.dirname(path)) for path in paths} == {
        'highcharts', 'highmaps', 'highstock'}
