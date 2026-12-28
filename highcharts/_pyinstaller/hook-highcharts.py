"""Include the page templates in programs built with PyInstaller."""
from PyInstaller.utils.hooks import collect_data_files

datas = collect_data_files('highcharts')
