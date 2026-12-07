import os
import tempfile

from catchment_data_api.catchment_data_api import CatchmentDataAPI
from catchment_data_api.cohorts import Cohorts
from catchment_data_api.crops import Crops
from catchment_data_api.static_data import StaticData


def main():
    api = CatchmentDataAPI()

    # catchment names, and the match for a partial name
    print("catchments")
    print(list(api.get_catchment_names()))
    print(api.format_catchment_name("blackwater"))
    print("#" * 50)

    # livestock in each electoral division of the catchment, and the catchment totals
    print("livestock")
    print(api.get_catchment_livestock_data_by_catchment_name("blackwater").head())
    print(api.get_catchment_livestock_total_pop_by_catchment_name("blackwater"))
    print("#" * 50)

    # land cover (ha) by cover type and soil type
    print("land cover")
    print(api.get_catchment_grass_data_by_catchment_name("blackwater").head())
    print(api.get_catchment_forest_data_by_catchment_name("blackwater").head())
    print("#" * 50)

    # the catchment herd split into cohorts, using the national ratios for the baseline year
    print("cohorts")
    print(Cohorts("blackwater").compute_cohort_population_in_catchment())
    print("#" * 50)

    # crop areas (ha): cultivated area x LUCAS crop shares
    print("crops")
    print(Crops().get_catchment_crops("blackwater"))
    print("#" * 50)

    # settings: the shipped defaults for baseline year 2020
    print("settings")
    settings = StaticData()
    print(settings.get_baseline_year(), settings.get_ewe_split_dict(), settings.get_global_ewe_prop())

    # your own settings file; with use_defaults=True, settings it leaves out come from the 2020 defaults
    with tempfile.TemporaryDirectory() as folder:
        path = os.path.join(folder, "my_settings.yaml")
        with open(path, "w") as f:
            f.write("baseline_year: 2020\newe_split_dict:\n  Lowland ewes: 0.7\n  Upland ewes: 0.3\n")
        mine = StaticData(path, use_defaults=True)
        print(mine.get_ewe_split_dict(), mine.filled_from_defaults)

        # without use_defaults, a missing setting is an error that names it
        try:
            StaticData(path)
        except KeyError as error:
            print(error)


if __name__ == "__main__":
    main()
