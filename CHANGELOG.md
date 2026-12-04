# Changelog

## v0.1.4 (unreleased)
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

## v0.1.3 (14/10/2024)
- MSA (mean species abundance) data: `get_catchment_msa_data` and `get_catchment_msa_data_by_catchment_name`.

## v0.1.2 (14/05/2024)
- `Crops` gives a catchment with no LUCAS points the `default_crop` from `config.yaml`.

## v0.1.1 (13/05/2024)
- Fixed an error with naming on Lee, Cork and Youghal Bay
- Validation via catchment_iter.py

## v0.1.0 (02/01/2024)

- First release of `catchment_data_api`!