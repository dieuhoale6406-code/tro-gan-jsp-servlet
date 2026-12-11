"""Compatibility entry point for the template-based course report builder.

Usage: python tools/create_report.py --template PATH --assets DIRECTORY
Use the original user-provided DOCX as template. It is never modified.
"""
from pathlib import Path
import runpy
runpy.run_path(str(Path(__file__).with_name("create_course_report.py")), run_name="__main__")
