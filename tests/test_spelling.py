"""Names are spelt correctly in the source and the README.

Misspellings found in the 0.1.4 review are listed in MISSPELT; none may come back. Lines that keep an old name
working on purpose carry the marker DEPRECATED_NAME. The public names that changed keep working for one release,
with a DeprecationWarning:
- database_manager.DataManager.data_engine_creater -> data_engine_creator
"""
import re
import unittest
import warnings

from _helpers import ROOT

MISSPELT = ["creater", "cathment"]
PATTERN = re.compile("|".join(MISSPELT), re.IGNORECASE)


def hits_in(paths):
    hits = []
    for path in paths:
        for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            if PATTERN.search(line) and "DEPRECATED_NAME" not in line:
                hits.append(f"{path.relative_to(ROOT)}:{n}")
    return hits


class NoMisspellings(unittest.TestCase):
    def test_source(self):
        self.assertEqual(hits_in(sorted((ROOT / "src").rglob("*.py"))), [])

    def test_readme(self):
        self.assertEqual(hits_in([ROOT / "README.md"]), [])


class OldNamesStillWork(unittest.TestCase):
    def test_data_engine_creater(self):
        from catchment_data_api.database_manager import DataManager
        dm = DataManager()
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            engine = dm.data_engine_creater()
        self.assertTrue(any(issubclass(w.category, DeprecationWarning) for w in caught))
        self.assertEqual(str(engine.url), str(dm.data_engine_creator().url))


if __name__ == "__main__":
    unittest.main()
