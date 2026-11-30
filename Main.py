"""Backward-compatible project entry point.

Use this file or run_jarvis.py to start the safe runtime foundation.
"""
from jarvis_core.cli import main


if __name__ == "__main__":
    raise SystemExit(main())
