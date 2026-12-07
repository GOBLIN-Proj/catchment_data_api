"""No public getter may raise a warning (consumers run their tests with warnings as errors).

On pandas 3 the old `inplace=True` calls raised Pandas4Warning inside get_formatted_catchment_grass_in_use.
"""
import unittest
import warnings

from _helpers import outputs


class NoWarnings(unittest.TestCase):
    def test_outputs_raise_no_warnings(self):
        with warnings.catch_warnings():
            warnings.simplefilter("error")
            for _stem, _obj in outputs():
                pass


if __name__ == "__main__":
    unittest.main()
