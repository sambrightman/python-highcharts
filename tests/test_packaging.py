"""Files that the installed package needs besides its modules."""
import os

from highcharts._pyinstaller import get_hook_dirs


def test_pyinstaller_hook():
    assert os.path.exists(os.path.join(get_hook_dirs()[0], 'hook-highcharts.py'))
