"""Regenerate the golden files in tests/golden/ from the installed catchment_data_api.

Usage (from the repo root): .venv/bin/python tests/tools/make_golden.py

Run it only in the commit of an approved dossier that changes results, and record the before and after numbers in
that dossier. The first set was written from catchment_data_api 0.1.3 (4ac3b69).
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from _helpers import GOLDEN, normalise, outputs  # noqa: E402


def main():
    GOLDEN.mkdir(exist_ok=True)
    count = 0
    for stem, obj in outputs():
        normalise(obj).to_csv(GOLDEN / f"{stem}.csv")
        count += 1
    print(f"wrote {count} files to {GOLDEN}")


if __name__ == "__main__":
    main()
