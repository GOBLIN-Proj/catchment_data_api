"""Runs the usage example shown in the README (kept in tests/example.py; tests/test_example.py checks it).

Run from any folder: python tests/test_catchment_data_api.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from example import main  # noqa: E402

if __name__ == "__main__":
    main()
