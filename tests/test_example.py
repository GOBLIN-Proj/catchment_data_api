"""The usage example (`tests/example.py`) runs, and the README shows it as it is.

The README's usage section is a copy of `tests/example.py`; if either changes without the other, this fails.
"""
import contextlib
import io
import re
import sys
import unittest

from _helpers import ROOT, TESTS

sys.path.insert(0, str(TESTS))
import example  # noqa: E402


class Example(unittest.TestCase):
    def test_runs(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            example.main()
        text = out.getvalue()
        for heading in ("catchments", "livestock", "land cover", "cohorts", "crops", "settings"):
            self.assertIn(heading, text)
        self.assertIn("Blackwater (Munster)", text)
        self.assertIn("{'Lowland ewes': 0.7, 'Upland ewes': 0.3} "
                      "['herd_relation_dict', 'ewe_proportion', 'default_crop']", text)
        self.assertIn("has no 'herd_relation_dict' setting", text)

    def test_readme_shows_the_example(self):
        readme = (ROOT / "README.md").read_bytes().decode("utf-8").replace("\r\n", "\n")
        blocks = re.findall(r"```python\n(.*?)```", readme, flags=re.S)
        source = (TESTS / "example.py").read_text(encoding="utf-8")
        self.assertIn(source, blocks)


if __name__ == "__main__":
    unittest.main()
