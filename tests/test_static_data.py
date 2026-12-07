"""Settings (StaticData): the shipped 2020 defaults, user settings files, and the checks on every file.

No setting is assumed. With no file, the shipped defaults for baseline year 2020 are used (what every consumer does).
A user's file must contain every setting, unless use_defaults=True, which fills the missing ones from the default
file for the same baseline year and records which.
"""
import tempfile
import unittest
from pathlib import Path

import yaml

from catchment_data_api.static_data import DEFAULT_BASELINE_YEAR, StaticData, default_config_path

SETTINGS = ("baseline_year", "herd_relation_dict", "ewe_split_dict", "ewe_proportion", "default_crop")


def shipped():
    with open(default_config_path(DEFAULT_BASELINE_YEAR)) as f:
        return yaml.safe_load(f)


class Temp(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.dir.cleanup)

    def write(self, config):
        path = Path(self.dir.name) / "settings.yaml"
        path.write_text(yaml.safe_dump(config))
        return str(path)


class Defaults(unittest.TestCase):
    def test_no_file_uses_2020_defaults(self):
        sd = StaticData()
        self.assertEqual(Path(sd.config_file).name, "defaults_2020.yaml")
        self.assertEqual(sd.get_baseline_year(), 2020)
        self.assertEqual(sd.get_ewe_split_dict(), {"Lowland ewes": 0.8, "Upland ewes": 0.2})
        self.assertEqual(sd.get_global_ewe_prop(), 0.505296592043949)
        self.assertEqual(sd.get_default_crop(), "Rapeseed and turnip rapeseed")
        self.assertEqual(sd.filled_from_defaults, [])


class UserFile(Temp):
    def test_complete_file_is_used_as_given(self):
        config = shipped()
        config["ewe_proportion"] = 0.52
        sd = StaticData(self.write(config))
        self.assertEqual(sd.get_global_ewe_prop(), 0.52)
        self.assertEqual(sd.filled_from_defaults, [])

    def test_missing_setting_raises_and_names_it(self):
        for name in SETTINGS:
            config = shipped()
            del config[name]
            with self.subTest(missing=name):
                with self.assertRaises(KeyError) as cm:
                    StaticData(self.write(config))
                self.assertIn(name, str(cm.exception))

    def test_use_defaults_fills_missing_and_records_them(self):
        sd = StaticData(self.write({"baseline_year": 2020, "ewe_proportion": 0.52}), use_defaults=True)
        self.assertEqual(sd.get_global_ewe_prop(), 0.52)
        self.assertEqual(sd.get_default_crop(), "Rapeseed and turnip rapeseed")
        self.assertEqual(sorted(sd.filled_from_defaults),
                         sorted(["herd_relation_dict", "ewe_split_dict", "default_crop"]))

    def test_use_defaults_needs_a_baseline_year(self):
        with self.assertRaises(KeyError) as cm:
            StaticData(self.write({"ewe_proportion": 0.52}), use_defaults=True)
        self.assertIn("baseline_year", str(cm.exception))

    def test_use_defaults_for_a_year_with_no_default_file(self):
        with self.assertRaises(FileNotFoundError) as cm:
            StaticData(self.write({"baseline_year": 2022}), use_defaults=True)
        self.assertIn("2022", str(cm.exception))


class Checks(Temp):
    BAD = [
        ("baseline_year", "2020"),
        ("baseline_year", True),
        ("ewe_split_dict", {"Lowland ewes": 0.8, "Upland ewes": 0.3}),
        ("ewe_split_dict", {"Lowland ewes": 1.0}),
        ("ewe_split_dict", {"Lowland ewes": 1.2, "Upland ewes": -0.2}),
        ("ewe_proportion", 1.5),
        ("ewe_proportion", 0),
        ("ewe_proportion", "0.5"),
        ("default_crop", ""),
        ("default_crop", 3),
        ("herd_relation_dict", {"Cattle": {}}),
        ("herd_relation_dict", "not a mapping"),
    ]

    def test_bad_values_raise(self):
        for name, value in self.BAD:
            config = shipped()
            config[name] = value
            with self.subTest(setting=name, value=value):
                with self.assertRaises(ValueError) as cm:
                    StaticData(self.write(config))
                self.assertIn(name, str(cm.exception))

    def test_bad_herd_relations_raise(self):
        cases = {
            "unknown parent": ("Cattle", "bulls", ["ewes"]),
            "sheep parent for cattle": ("Cattle", "bulls", ["Upland ewes"]),
            "empty parent list": ("Sheep", "Upland ram", []),
        }
        for label, (group, cohort, parents) in cases.items():
            config = shipped()
            config["herd_relation_dict"][group][cohort] = parents
            with self.subTest(case=label):
                with self.assertRaises(ValueError):
                    StaticData(self.write(config))

    def test_checks_apply_to_filled_in_values_too(self):
        with self.assertRaises(ValueError):
            StaticData(self.write({"baseline_year": 2020, "ewe_proportion": 2}), use_defaults=True)


if __name__ == "__main__":
    unittest.main()
