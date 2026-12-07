# Changelog

## v0.1.4 (07/12/2026)
- Wider dependency ranges, so the package no longer holds back the packages that use it: Python >=3.9,<4,
  pandas >=2.1.4,<4, numpy >=1.25,<3, SQLAlchemy >=1.4,<3. Outputs are identical at both ends (pandas 2.1.4 /
  numpy 1.26.4 / SQLAlchemy 1.4.54 and pandas 3 / numpy 2 / SQLAlchemy 2).
- `get_formatted_catchment_grass_in_use` no longer uses `inplace=True`, which raised a Pandas4Warning on pandas 3.
  Same output.
- The bundled database is renamed `catchment_data_api_database_0.1.4.db`: its name carries the package version, and
  the code takes it from one constant (`catchment_data_api.database.DATABASE_FILE`). Same data.
- Tests: golden outputs (whole tables, plus three catchments), the frozen interface used by the consumers, no
  warnings, the database file name.
- CI tests the oldest and latest dependency sets with warnings as errors; one required `ci` check.
- README install command fixed (the package name was misspelt).
- README: data sources listed (land cover, soils, crops, MSA), a link to the documentation, badges updated; the
  usage example (`tests/example.py`) now covers land cover, cohorts, crops and settings, and
  `tests/test_example.py` checks that it runs and that the README shows it as it is. All 47 golden outputs
  are byte-identical to those of v0.1.3.
- Settings: `config_data/config.yaml` is now `config_data/defaults_2020.yaml`, the default settings for baseline year
  2020. `StaticData()` uses it, as before. `StaticData(config_file)` loads a user's settings file, which must contain
  every setting; `StaticData(config_file, use_defaults=True)` fills missing settings from the default file for the
  file's `baseline_year` and lists them in `filled_from_defaults`. Every file is checked on loading: a missing setting
  raises `KeyError` and an invalid one `ValueError`, naming it. Previously a missing setting was silently replaced
  by `{}`.
- `DataManager.data_engine_creater` renamed `data_engine_creator`; the old name works for one release with a
  `DeprecationWarning`.
- Internal tidy-up with identical outputs: one table reader (SQL through `sqlalchemy.text`), one by-catchment filter,
  one cohort loop.

## v0.1.3 (14/10/2024)
- MSA (mean species abundance) data: `get_catchment_msa_data` and `get_catchment_msa_data_by_catchment_name`.

## v0.1.2 (14/05/2024)
- `Crops` gives a catchment with no LUCAS points the `default_crop` from `config.yaml`.

## v0.1.1 (13/05/2024)
- Fixed an error with naming on Lee, Cork and Youghal Bay
- Validation via catchment_iter.py

## v0.1.0 (02/01/2024)

- First release of `catchment_data_api`!