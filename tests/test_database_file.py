"""The bundled database's file name carries the package version (`.goblin-context/RULES.md`, "Package databases").

Each release renames the file, whether or not the data changed, so the name always says which release it shipped in.
"""
import re
import unittest
from importlib.metadata import version
from pathlib import Path

from _helpers import ROOT


def pyproject_version():
    text = (ROOT / "pyproject.toml").read_text()
    return re.search(r'^version\s*=\s*"([^"]+)"', text, re.M).group(1)


class DatabaseFile(unittest.TestCase):
    def test_name_matches_package_version(self):
        from catchment_data_api.database import DATABASE_FILE
        self.assertEqual(DATABASE_FILE, f"catchment_data_api_database_{pyproject_version()}.db")
        self.assertEqual(version("catchment_data_api"), pyproject_version())

    def test_file_exists_and_is_the_only_database(self):
        from catchment_data_api.database import get_database_path, get_local_dir
        self.assertTrue(Path(get_database_path()).is_file())
        others = [p.name for p in Path(get_local_dir()).iterdir()
                  if p.is_file() and p.suffix not in (".py", ".pyc")]
        self.assertEqual(others, [Path(get_database_path()).name])

    def test_data_manager_reads_it(self):
        from catchment_data_api.database import get_database_path
        from catchment_data_api.database_manager import DataManager
        url = str(DataManager().engine.url)
        self.assertEqual(Path(url.replace("sqlite:///", "")), Path(get_database_path()))


if __name__ == "__main__":
    unittest.main()
