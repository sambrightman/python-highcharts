"""Run every example, and check that it produces a page."""
import glob
import os

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXAMPLES = sorted(glob.glob(os.path.join(ROOT, 'examples', '*', '*.py')))


def example_name(path):
    return os.path.relpath(path, os.path.join(ROOT, 'examples'))


@pytest.mark.filterwarnings('error:Option')
@pytest.mark.parametrize('path', EXAMPLES, ids=example_name)
def test_example(run_example, path):
    chart = run_example(path)
    assert chart.data_temp
    assert '<div id="%s"' % chart.div_name in chart.htmlcontent


def test_examples_are_found():
    assert {example_name(path).split(os.sep)[0] for path in EXAMPLES} == {
        'highcharts', 'highmaps', 'highstock'}
