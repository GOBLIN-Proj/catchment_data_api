"""Shared helpers for the characterisation tests: paths, the outputs covered by the golden files, and CSV handling.

The paths are absolute, so the tests run from any folder. No test writes into a data folder.
"""
import io
from pathlib import Path

import pandas as pd

TESTS = Path(__file__).resolve().parent
ROOT = TESTS.parent
GOLDEN = TESTS / "golden"

# Three catchments that between them reach every branch of the code:
# - Blackwater (Munster): a large herd; some of its EDs are shared with neighbouring catchments;
# - Mal Bay: no LUCAS points, so Crops gives it the default crop from config_data/defaults_2020.yaml;
# - Ballyteigue-Bannow: no peat rows, so the peat getter returns an empty table.
CATCHMENTS = ("Blackwater (Munster)", "Mal Bay", "Ballyteigue-Bannow")

WHOLE = (
    "get_national_herd_raw",
    "get_catchment_livestock_data",
    "get_catchment_forest_data",
    "get_catchment_grass_data",
    "get_catchment_cultivated_data",
    "get_catchment_peat_data",
    "get_catchment_lucas_data",
    "get_catchment_grass_in_use",
    "get_formatted_catchment_grass_in_use",
    "get_catchment_msa_data",
)
BY_NAME = (
    "get_catchment_livestock_data_by_catchment_name",
    "get_catchment_livestock_total_pop_by_catchment_name",
    "get_catchment_forest_data_by_catchment_name",
    "get_catchment_cultivated_data_by_catchment_name",
    "get_catchment_peat_data_by_catchment_name",
    "get_catchment_lucas_data_by_catchment_name",
    "get_catchment_grass_data_by_catchment_name",
    "get_catchment_msa_data_by_catchment_name",
)


def slug(text):
    return "".join(c if c.isalnum() else "_" for c in text).strip("_")


def outputs():
    """Yield (golden file stem, DataFrame) for every output the golden files cover."""
    from catchment_data_api.catchment_data_api import CatchmentDataAPI
    from catchment_data_api.cohorts import Cohorts
    from catchment_data_api.crops import Crops

    api = CatchmentDataAPI()
    crops = Crops()
    for method in WHOLE:
        yield method, getattr(api, method)()
    yield "get_catchment_names", pd.DataFrame({"name": list(api.get_catchment_names())})
    for name in CATCHMENTS:
        s = slug(name)
        yield f"format_catchment_name__{s}", pd.DataFrame({"matched": [api.format_catchment_name(name)]})
        for method in BY_NAME:
            yield f"{method}__{s}", getattr(api, method)(name)
        yield f"crops__{s}", crops.get_catchment_crops(name)
        cohorts = Cohorts(name)
        yield f"cohorts_coef__{s}", cohorts.coef
        yield f"cohorts_population__{s}", cohorts.compute_cohort_population_in_catchment()


def normalise(obj):
    """A plain DataFrame with flat string column names, so it survives a CSV round trip.

    MultiIndex columns (the grass tables) are joined with "|"; their level names are checked by the interface test.
    A dict becomes a one-column frame.
    """
    if isinstance(obj, dict):
        obj = pd.Series(obj).to_frame("value")
    df = obj.copy()
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = ["|".join(str(part) for part in col) for col in df.columns]
    else:
        df.columns = [str(c) for c in df.columns]
    return df


def roundtrip(obj):
    """Write to CSV and read back, as the golden files were stored, so the two compare like for like."""
    buf = io.StringIO()
    normalise(obj).to_csv(buf)
    buf.seek(0)
    return pd.read_csv(buf, index_col=0)
