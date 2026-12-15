#!/usr/bin/env python3
"""Convenience launcher: python main.py [IP ...] [--html output/report.html]"""
import sys

from ipgeo.cli import main

if __name__ == "__main__":
    sys.exit(main())
