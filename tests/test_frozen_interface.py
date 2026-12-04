"""The interface the nine consumers rely on (`.goblin-context/interfaces/catchment_data_api.md`).

Changing anything tested here needs a gated, coordinated change across those packages.
"""
import inspect
import unittest

from catchment_data_api.catchment_data_api import CatchmentDataAPI
from catchment_data_api.cohorts import Cohorts
from catchment_data_api.crops import Crops
from catchment_data_api.static_data import StaticData

NAME = "Blackwater (Munster)"
LAND = ["catchment", "cover_type", "soil_type", "total_hectares"]
SOILS = {"mineral", "misc", "peaty_mineral", "peat"}


def params(func):
    return [p for p in inspect.signature(func).parameters if p != "self"]


class Signatures(unittest.TestCase):
    def test_constructors_and_methods(self):
        self.assertEqual(params(CatchmentDataAPI.__init__), [])
        self.assertEqual(params(CatchmentDataAPI.format_catchment_name), ["catchment_name"])
        for kind in ("forest", "peat", "cultivated", "grass", "msa"):
            method = getattr(CatchmentDataAPI, f"get_catchment_{kind}_data_by_catchment_name")
            with self.subTest(kind=kind):
                self.assertEqual(params(method), ["catchment_name"])
        self.assertEqual(params(Crops.__init__), [])
        self.assertEqual(len(params(Crops._derive_crops)), 1)   # crop_lca calls the private name
        self.assertEqual(len(params(Crops.get_catchment_crops)), 1)
        self.assertEqual(len(params(Cohorts.__init__)), 1)
        self.assertEqual(params(Cohorts.compute_cohort_population_in_catchment), [])


class Tables(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.api = CatchmentDataAPI()

    def test_land_tables(self):
        for kind in ("forest", "peat", "cultivated"):
            df = getattr(self.api, f"get_catchment_{kind}_data_by_catchment_name")(NAME)
            with self.subTest(kind=kind):
                self.assertEqual(list(df.columns), LAND)
                self.assertTrue(set(df.soil_type) <= SOILS)

    def test_grass_level_names(self):
        df = self.api.get_catchment_grass_data_by_catchment_name(NAME)
        self.assertEqual(len(df), 1)
        self.assertEqual(list(df.columns.names), ["cover_type", "soil_type"])
        covers = set(df.columns.get_level_values("cover_type")) - {"catchment"}
        self.assertEqual(covers, {"Pasture", "Rough_grazing_in_use"})
        self.assertTrue(set(df.columns.get_level_values("soil_type")) - {""} <= SOILS)
        # the transposed frame groups by either level, as grassland_production and landcover_assignment do
        values = df.drop(columns="catchment", level="cover_type")
        self.assertEqual(sorted(values.T.groupby(level="cover_type").sum().index),
                         ["Pasture", "Rough_grazing_in_use"])
        self.assertTrue(set(values.T.groupby(level="soil_type").sum().index) <= SOILS)

    def test_msa_one_row_per_level_2_type(self):
        df = self.api.get_catchment_msa_data_by_catchment_name(NAME)
        self.assertEqual(list(df.columns), ["catchment", "level_1_type", "level_2_type", "msa", "total_hectares"])
        self.assertFalse(df.level_2_type.duplicated().any())   # goblin_bio_metrics calls .item()

    def test_crops(self):
        df = Crops()._derive_crops(NAME)
        self.assertEqual(list(df.columns), ["catchment", "crop", "area_ha"])
        default = Crops()._derive_crops("Mal Bay")
        self.assertEqual(list(default.crop), ["Rapeseed and turnip rapeseed"])

    def test_cohorts(self):
        df = Cohorts(NAME).compute_cohort_population_in_catchment()
        self.assertEqual(list(df.index), [StaticData().get_baseline_year()])
        expected = {"dairy_cows", "suckler_cows", "Upland ewes", "Lowland ewes"}
        for cohorts in StaticData().get_herd_relation_dict().values():   # nested: Cattle / Sheep -> cohorts
            expected |= set(cohorts)
        self.assertTrue(expected <= set(df.columns))

    def test_name_matching(self):
        self.assertEqual(self.api.format_catchment_name("blackwater munster"), NAME)

    def test_known_quirks(self):
        # columns differ between livestock (Catchment) and land tables (catchment)
        self.assertIn("Catchment", self.api.get_catchment_livestock_data().columns)
        # an unmatched name gives an empty frame, not an error
        self.assertTrue(self.api.get_catchment_forest_data_by_catchment_name("Nowhere Xyz").empty)
        empty = self.api.get_catchment_livestock_total_pop_by_catchment_name("Nowhere Xyz")
        self.assertEqual(list(empty.columns), ["Catchment", "Dairy pop", "Beef pop", "Sheep pop"])


if __name__ == "__main__":
    unittest.main()
