import os

# The bundled SQLite database. The version in the name is the package version it ships in; it is renamed at every
# release, whether or not the data changed (.goblin-context RULES "Package databases").
DATABASE_FILE = "catchment_data_api_database_0.1.4.db"


def get_local_dir():
    """Gets the directory containing this script

    Returns:
        str: full path to the the script's directory
    """
    return os.path.dirname(os.path.realpath(__file__))


def get_database_path():
    """Full path to the package database (``DATABASE_FILE``)."""
    return os.path.join(get_local_dir(), DATABASE_FILE)
