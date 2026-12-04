"""Golden-output regression: every output covered by `_helpers.outputs()` must match the recorded baseline.

The baseline is catchment_data_api 0.1.3 (4ac3b69), written 2026-12-04 by `tests/tools/make_golden.py` and stored in
`tests/golden/`. Before it was written, the outputs were checked to be identical on pandas 2.1.4 / numpy 1.26.4 /
SQLAlchemy 1.4.54 and pandas 3.1.1 / numpy 2.5.5 / SQLAlchemy 2.1.9.

A result may change only through an approved dossier. When one is approved, regenerate the golden files in the same
commit and record the before and after numbers in the dossier.
"""
import unittest

import pandas as pd

from _helpers import GOLDEN, outputs, roundtrip


class GoldenOutputs(unittest.TestCase):
    def test_outputs_match_baseline(self):
        seen = set()
        for stem, obj in outputs():
            seen.add(stem)
            with self.subTest(output=stem):
                expected = pd.read_csv(GOLDEN / f"{stem}.csv", index_col=0)
                pd.testing.assert_frame_equal(roundtrip(obj), expected, check_exact=False, rtol=1e-12, atol=0)
        # every golden file is still produced (none silently dropped)
        self.assertEqual(seen, {p.stem for p in GOLDEN.glob("*.csv")})


if __name__ == "__main__":
    unittest.main()
