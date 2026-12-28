"""Build a program with PyInstaller. Here because this folder's tests can use other tools."""
import os
import subprocess
import sys

import highcharts
from highcharts._pyinstaller import get_hook_dirs

PROGRAM = """
from highcharts import Highchart, Highmap, Highstock
for cls in (Highchart, Highmap, Highstock):
    assert 'Highcharts.' in cls().htmlcontent
print('made all charts')
"""


def test_program_has_the_templates(tmp_path):
    (tmp_path / 'program.py').write_text(PROGRAM)
    # PyInstaller finds the hook by itself if the package is installed, but not in a checkout
    subprocess.run([sys.executable, '-m', 'PyInstaller', '--onedir', '--log-level=ERROR',
                    '--additional-hooks-dir', get_hook_dirs()[0], 'program.py'],
                   cwd=str(tmp_path), check=True, env=dict(
                       os.environ, PYTHONPATH=os.path.dirname(os.path.dirname(highcharts.__file__))))
    output = subprocess.check_output([str(tmp_path / 'dist' / 'program' / 'program')])
    assert output.decode().strip() == 'made all charts'
