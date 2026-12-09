"""
FICO Management - Launcher Principal
Punct de pornire pentru executabilul FICO_Management.exe
"""

from __future__ import annotations
import sys
import os

# Ajustare DPI pe Windows
try:
    import ctypes
    ctypes.windll.shcore.SetProcessDpiAwareness(1)
except Exception:
    pass

from app_ui import launch_app


def main():
    launch_app()


if __name__ == "__main__":
    main()
