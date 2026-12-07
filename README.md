# catchment_data_api
[![license](https://img.shields.io/badge/License-MIT-red)](https://github.com/GOBLIN-Proj/catchment_data_api/blob/main/LICENSE)
[![python](https://img.shields.io/badge/python-3.9%2B-blue?logo=python&logoColor=white)](https://github.com/GOBLIN-Proj/catchment_data_api)
[![docs](https://img.shields.io/badge/docs-GitHub%20Pages-blue)](https://goblin-proj.github.io/catchment_data_api/html/index.html)
[![Code style: black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)

API for retrieval of catchment data for land cover and livestock. The data are bundled with the package as one SQLite database (`catchment_data_api_database_<version>.db`), so no network access is needed.

Data sources:
- land cover: the most recent [National Land Cover Map](https://www.tailte.ie/en/surveying/products/professional-mapping/national-land-cover-map/) (Tailte Éireann; also available from the [EPA](https://www.epa.ie/our-services/monitoring--assessment/assessment/land/national-land-cover-map/));
- soils: the [Teagasc Soils Map](https://www.teagasc.ie/environment/soil/soil-maps/) (also available from the EPA);
- crops: the [LUCAS land use and land cover survey](https://ec.europa.eu/eurostat/statistics-explained/index.php?title=LUCAS_-_Land_use_and_land_cover_survey) (Eurostat; LUCAS data are also distributed by the [JRC ESDAC](https://esdac.jrc.ec.europa.eu/projects/lucas));
- mean species abundance (MSA): [GLOBIO](https://www.globio.info/relationship_msa_pdf).

Documentation: https://goblin-proj.github.io/catchment_data_api/html/index.html

## Installation

Install from github 

```bash
pip install "catchment_data_api@git+https://github.com/GOBLIN-Proj/catchment_data_api.git@main" 
```

Install from PyPI

```bash
pip install catchment_data_api
```


## Usage

Catchment names are matched loosely: `"blackwater"` finds `Blackwater (Munster)`. The example below is `tests/example.py`; `tests/test_example.py` checks that it runs and that this copy matches it.

```python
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
```

### Settings

The cohort and crop calculations use five settings: `baseline_year`, `herd_relation_dict`, `ewe_split_dict`, `ewe_proportion` and `default_crop`. The package ships the default settings for baseline year 2020 (`config_data/defaults_2020.yaml`). `CatchmentDataAPI`, `Cohorts` and `Crops` always use these defaults.

`StaticData` loads settings on its own:
- `StaticData()`: the 2020 defaults;
- `StaticData("my_settings.yaml")`: your file, which must contain every setting;
- `StaticData("my_settings.yaml", use_defaults=True)`: settings missing from your file are filled from the defaults for its `baseline_year`, and listed in `filled_from_defaults`.

No setting is assumed in the code: a missing setting raises `KeyError` and an invalid one raises `ValueError`, each naming the setting and the file.

## Contributing

Interested in contributing? Check out the contributing guidelines. Please note that this project is released with a Code of Conduct. By contributing to this project, you agree to abide by its terms.

## License

`catchment_data_api` was created by Colm Duffy. It is licensed under the terms of the MIT license.

## Credits

`catchment_data_api` was created with [`cookiecutter`](https://cookiecutter.readthedocs.io/en/latest/) and the `py-pkgs-cookiecutter` [template](https://github.com/py-pkgs/py-pkgs-cookiecutter).
