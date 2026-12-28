"""Fixtures shared by all tests."""
import ast
import io
import json
import os
import re
import sys

import pytest
from future.standard_library import install_aliases
install_aliases()
import urllib.request

# Python 2 keeps relative module paths, which break when run_example changes folder
sys.path[:] = [os.path.abspath(path) for path in sys.path]

from highcharts import Highchart, Highmap, Highstock
from local_data import LocalHandler


@pytest.fixture(autouse=True)
def local_data(monkeypatch):
    """Keep the tests off the network."""
    monkeypatch.setattr('highcharts.cdn.downloads', {})
    urllib.request.install_opener(urllib.request.build_opener(LocalHandler()))
    yield
    urllib.request.install_opener(None)


@pytest.fixture(params=[Highchart, Highmap, Highstock], ids=lambda cls: cls.__name__)
def chart_class(request):
    """Run a test once for each kind of chart."""
    return request.param


@pytest.fixture
def run_example(tmpdir):
    """Run an example script in an empty folder, and return its chart."""
    def run(path):
        with io.open(path, encoding='utf-8') as f:
            code = compile(f.read().encode('utf-8'), path, 'exec')
        namespace = {'__name__': '__main__'}
        with tmpdir.as_cwd():
            exec(code, namespace)
        return namespace['H']
    return run


@pytest.fixture
def run_notebook():
    """Run an example notebook, and return the chart on the last line of its last cell."""
    def run(path):
        with io.open(path, encoding='utf-8') as f:
            cells = [cell for cell in json.load(f)['cells'] if cell['cell_type'] == 'code']
        code = ast.parse('\n'.join(''.join(cell['source']) for cell in cells).encode('utf-8'), path)
        last = ast.Expression(code.body.pop().value)
        namespace = {'__name__': '__main__'}
        exec(compile(code, path, 'exec'), namespace)
        return eval(compile(last, path, 'eval'), namespace)
    return run


@pytest.fixture
def page_options():
    """Return a function that reads the options object written to a chart's page."""
    def read(chart):
        text = re.search(r'var option = (.*)', chart.htmlcontent).group(1)
        return json.JSONDecoder().raw_decode(text)[0]
    return read
