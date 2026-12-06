"""
Static Data Module
------------------

This module contains the StaticData class, which is responsible for managing and accessing static configuration data used in catchment analysis.

No setting is assumed in the code. The package ships one default settings file per baseline year
(``config_data/defaults_<year>.yaml``; today only 2020):

- ``StaticData()`` uses the shipped defaults for :data:`DEFAULT_BASELINE_YEAR` (2020);
- ``StaticData(config_file)`` uses the given file, which must contain every setting;
- ``StaticData(config_file, use_defaults=True)`` fills any setting missing from the file from the default file for
  the file's ``baseline_year``, and lists the filled settings in ``filled_from_defaults``.

Every file, user or default, is checked when it is loaded; a missing or invalid setting raises an error that names it.
"""
import math
import os
import numbers

import yaml
from catchment_data_api.config_data import get_local_dir

#: The baseline year whose default settings are used when no settings file is given.
DEFAULT_BASELINE_YEAR = 2020

#: Every setting a settings file must provide.
SETTINGS = ("baseline_year", "herd_relation_dict", "ewe_split_dict", "ewe_proportion", "default_crop")

#: The parent animals each herd group may refer to (the columns of the catchment herd table).
HERD_PARENTS = {"Cattle": {"dairy_cows", "suckler_cows"}, "Sheep": {"Upland ewes", "Lowland ewes"}}


def default_config_path(baseline_year):
    """Path of the shipped default settings file for ``baseline_year`` (it may not exist)."""
    return os.path.join(get_local_dir(), f"defaults_{baseline_year}.yaml")


def _is_number(value):
    return isinstance(value, numbers.Real) and not isinstance(value, bool)


def check_settings(config, source):
    """Raise ``KeyError`` for a missing setting and ``ValueError`` for an invalid one, naming it and ``source``."""
    for name in SETTINGS:
        if name not in config:
            raise KeyError(f"{source} has no '{name}' setting. catchment_data_api has no default for it.")

    def bad(name, why):
        raise ValueError(f"'{name}' in {source} {why} (got {config[name]!r}).")

    year = config["baseline_year"]
    if not isinstance(year, int) or isinstance(year, bool):
        bad("baseline_year", "must be a whole number")

    herd = config["herd_relation_dict"]
    if not isinstance(herd, dict) or set(herd) != set(HERD_PARENTS):
        bad("herd_relation_dict", "must have exactly the groups Cattle and Sheep")
    for group, allowed in HERD_PARENTS.items():
        cohorts = herd[group]
        if not isinstance(cohorts, dict) or not cohorts:
            bad("herd_relation_dict", f"must give the {group} cohorts")
        for cohort, parents in cohorts.items():
            if not isinstance(parents, list) or not parents or not set(parents) <= allowed:
                bad("herd_relation_dict",
                    f"must map {group} cohort '{cohort}' to a non-empty list of {sorted(allowed)}")

    split = config["ewe_split_dict"]
    if not isinstance(split, dict) or set(split) != HERD_PARENTS["Sheep"]:
        bad("ewe_split_dict", "must have exactly the keys 'Upland ewes' and 'Lowland ewes'")
    if not all(_is_number(v) and 0 <= v <= 1 for v in split.values()):
        bad("ewe_split_dict", "must give each share as a number between 0 and 1")
    if not math.isclose(sum(split.values()), 1, abs_tol=1e-9):
        bad("ewe_split_dict", "shares must add up to 1")

    prop = config["ewe_proportion"]
    if not _is_number(prop) or not 0 < prop <= 1:
        bad("ewe_proportion", "must be a number greater than 0 and at most 1")

    crop = config["default_crop"]
    if not isinstance(crop, str) or not crop.strip():
        bad("default_crop", "must be a non-empty crop name")


class StaticData:
    """
    A class for managing and accessing static configuration data used in catchment analysis.

    This class loads configuration data from a YAML file, including information such as
    baseline year, herd relation configurations, ewe split ratios, and ewe proportions
    for catchment data analysis.

    Args:
        config_file (str, optional): A settings file. ``None`` (the default) uses the shipped defaults for
            baseline year 2020.
        use_defaults (bool): Fill settings missing from ``config_file`` from the shipped default file for its
            ``baseline_year``. Without it, a missing setting raises ``KeyError``.

    Attributes:
        config_file (str): The settings file that was loaded.
        catchment_config (dict): A dictionary containing all the configuration data, after any filling from defaults.
        filled_from_defaults (list): The settings taken from the default file (empty unless ``use_defaults``).
        baseline_year (int): The baseline year for data analysis.
        herd_relation_dict (dict): A dictionary describing the relationships between different herd types.
        ewe_split_dict (dict): A dictionary containing the split ratios for upland and lowland ewes.
        ewe_proportion (float): The global proportion of ewes in the sheep population.
        default_crop (str): The crop given to a catchment with no LUCAS points.
    """
    def __init__(self, config_file=None, use_defaults=False):
        if config_file is None:
            config_file = default_config_path(DEFAULT_BASELINE_YEAR)
        self.config_file = config_file
        config = self.get_config_data(config_file) or {}
        if not isinstance(config, dict):
            raise ValueError(f"{config_file} must hold settings as 'name: value' lines.")

        self.filled_from_defaults = []
        if use_defaults:
            if "baseline_year" not in config:
                raise KeyError(f"{config_file} has no 'baseline_year' setting; it is needed to choose the "
                               "default settings file.")
            default_path = default_config_path(config["baseline_year"])
            if not os.path.isfile(default_path):
                raise FileNotFoundError(f"No default settings for baseline year {config['baseline_year']} "
                                        f"({default_path} does not exist).")
            defaults = self.get_config_data(default_path)
            for name in SETTINGS:
                if name not in config:
                    config[name] = defaults[name]
                    self.filled_from_defaults.append(name)

        check_settings(config, config_file)
        self.catchment_config = config
        self.baseline_year = config["baseline_year"]
        self.herd_relation_dict = config["herd_relation_dict"]
        self.ewe_split_dict = config["ewe_split_dict"]
        self.ewe_proportion = config["ewe_proportion"]
        self.default_crop = config["default_crop"]


    def get_config_data(self, config_file):
        """
        Load and return the configuration data from the specified file.

        Args:
            config_file (str): The path to the configuration file.

        Returns:
            dict: The configuration data loaded from the file.
        """
        with open(config_file, "r") as file:
            config_data = yaml.safe_load(file)

        return config_data

    def get_baseline_year(self):
        """
        Retrieves the baseline year.

        Returns:
            int: The baseline year.
        """
        return self.baseline_year

    def get_herd_relation_dict(self):
        """
        Retrieves the herd relation dictionary.

        Returns:
            dict: The herd relation dictionary.
        """
        return self.herd_relation_dict


    def get_ewe_split_dict(self):
        """
        Retrieves the ewe split dictionary.

        Returns:
            dict: The ewe split dictionary.
        """
        return self.ewe_split_dict


    def get_global_ewe_prop(self):
        """
        Retrieves the global ewe proportion.

        Returns:
            float: The share of the sheep population that are ewes.
        """
        return self.ewe_proportion

    def get_default_crop(self):
        """
        Retrieves the default crop.

        Returns:
            str: The crop given to a catchment with no LUCAS points.
        """
        return self.default_crop
