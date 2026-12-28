"""Tells PyInstaller about the hook in this folder, through the entry point in pyproject.toml."""
import os


def get_hook_dirs():
    return [os.path.dirname(__file__)]
